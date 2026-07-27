from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from strategies.phase4c_momentum_2x_next_open import run_phase4c_next_open_on_period

STOCKS_DIR = ROOT / "data" / "stocks"
ELIGIBLE_PATH = ROOT / "config" / "eligible_stocks.json"
NOTES_PATH = ROOT / "config" / "data_availability_notes.md"
BAND_SELECTION_PATH = ROOT / "config" / "phase4c_next_open_band_selection.json"
OUTPUT_DIR = ROOT / "output"

YEARS_DATA = list(range(2012, 2027))
YEARS_REPORT = list(range(2017, 2027))


def parse_partial_history_notes(path: Path) -> Dict[str, int]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"-\s+([A-Z0-9&\-]+):\s+data starts after\s+(\d{4})", re.IGNORECASE)
    out: Dict[str, int] = {}
    for m in pattern.finditer(text):
        out[m.group(1).upper()] = int(m.group(2)) + 1
    return out


def load_eligible_symbols(path: Path) -> List[str]:
    if not path.exists():
        raise FileNotFoundError(f"Missing eligible symbols file: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    return sorted({str(x).strip().upper() for x in payload if str(x).strip()})


def load_selected_band(path: Path) -> float:
    if not path.exists():
        raise FileNotFoundError(f"Missing frozen band selection: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    selected = payload.get("selected_band_r")
    if selected is None:
        raise ValueError(f"selected_band_r missing in {path}")
    return float(selected)


def load_stock_ohlc(symbol: str) -> Tuple[pd.DataFrame, str]:
    symbol_dir = STOCKS_DIR / symbol
    if not symbol_dir.exists():
        return pd.DataFrame(), "MISSING_SYMBOL_FOLDER"

    frames: List[pd.DataFrame] = []
    for year in YEARS_DATA:
        file_path = symbol_dir / f"{symbol}_{year}.csv"
        if not file_path.exists():
            continue

        dfy = pd.read_csv(file_path)
        expected_cols = ["Date", "Open", "High", "Low", "Close"]
        if not all(col in dfy.columns for col in expected_cols):
            raise ValueError(f"{file_path} missing required OHLC columns")

        dfx = dfy[expected_cols].copy()
        for col in ["Open", "High", "Low", "Close"]:
            dfx[col] = pd.to_numeric(dfx[col], errors="coerce")
        dfx = dfx.dropna(subset=["Date", "Open", "High", "Low", "Close"]).copy()
        frames.append(dfx)

    if not frames:
        return pd.DataFrame(), "NO_YEAR_FILES"

    df = pd.concat(frames, ignore_index=True)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).copy()
    df = df.sort_values("Date").drop_duplicates(subset=["Date"]).reset_index(drop=True)
    return df, "OK"


def detect_impulse_events(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x["fractal_high"] = False
    for i in range(2, len(x) - 2):
        if (
            x.loc[i, "High"] > x.loc[i - 1, "High"]
            and x.loc[i, "High"] > x.loc[i - 2, "High"]
            and x.loc[i, "High"] > x.loc[i + 1, "High"]
            and x.loc[i, "High"] > x.loc[i + 2, "High"]
        ):
            x.loc[i, "fractal_high"] = True

    x["BOS"] = False
    last_fractal_high = None
    for i in range(len(x)):
        if x.loc[i, "fractal_high"]:
            last_fractal_high = x.loc[i, "High"]
        if last_fractal_high is not None and x.loc[i, "Close"] > last_fractal_high:
            x.loc[i, "BOS"] = True
            last_fractal_high = None

    x["Body"] = (x["Close"] - x["Open"]).abs()
    x["AvgBody10"] = x["Body"].rolling(window=10).mean()
    x["Range"] = x["High"] - x["Low"]
    x["CloseLocation"] = 0.0
    valid = x["Range"] != 0
    x.loc[valid, "CloseLocation"] = (x.loc[valid, "Close"] - x.loc[valid, "Low"]) / x.loc[valid, "Range"]

    bos = x[x["BOS"] == True].copy()
    cond = (
        bos["AvgBody10"].notna()
        & (bos["Body"] >= 1.5 * bos["AvgBody10"])
        & (bos["CloseLocation"] >= 0.75)
    )
    impulses = bos[cond][["Date"]].copy().reset_index(drop=True)
    impulses["ImpulseQualified"] = True
    return impulses


def build_yearly_rows(
    symbol: str,
    full_df: pd.DataFrame,
    full_impulses: pd.DataFrame,
    year: int,
    band_r: float,
) -> List[Dict[str, object]]:
    year_start = pd.Timestamp(f"{year}-01-01")
    year_end = pd.Timestamp(f"{year}-12-31")
    impulses_year = full_impulses[
        (full_impulses["Date"] >= year_start) & (full_impulses["Date"] <= year_end)
    ].copy()
    if impulses_year.empty:
        return []

    full_start = pd.to_datetime(full_df["Date"].min())
    full_end = pd.to_datetime(full_df["Date"].max())
    period_results = run_phase4c_next_open_on_period(
        full_df=full_df,
        full_impulses=impulses_year,
        start_date=full_start,
        end_date=full_end,
        entry_band_r=band_r,
    )
    if period_results.empty:
        return []

    rows: List[Dict[str, object]] = []
    for _, rec in period_results.iterrows():
        outcome = str(rec.get("Outcome", "")).upper()
        impulse_date = pd.to_datetime(rec["ImpulseDate"])

        exit_date = ""
        exit_price = ""
        r_value = ""
        pnl = ""
        if outcome in {"WIN", "LOSS"}:
            # Reconstruct deterministic exit using same OHLC sequence.
            match_idx = full_df.index[full_df["Date"] == impulse_date]
            if len(match_idx) == 0:
                continue
            impulse_index = int(match_idx[0])
            stop = float(rec["StopPrice"])
            target = float(rec["TargetPrice"])
            entry = float(rec["EntryPrice"]) if pd.notna(rec["EntryPrice"]) else None

            if entry is not None:
                for j in range(impulse_index + 1, len(full_df)):
                    high_j = float(full_df.loc[j, "High"])
                    low_j = float(full_df.loc[j, "Low"])
                    date_j = pd.to_datetime(full_df.loc[j, "Date"]).strftime("%Y-%m-%d")

                    if low_j <= stop:
                        exit_date = date_j
                        exit_price = stop
                        r_value = -1.0
                        pnl = stop - entry
                        break
                    if high_j >= target:
                        exit_date = date_j
                        exit_price = target
                        r_value = (target - entry) / (entry - stop)
                        pnl = target - entry
                        break

        rows.append(
            {
                "Stock": symbol,
                "ImpulseDate": impulse_date.strftime("%Y-%m-%d"),
                "Entry": rec.get("EntryPrice", ""),
                "Stop": rec.get("StopPrice", ""),
                "Target": rec.get("TargetPrice", ""),
                "Outcome": outcome,
                "SkipReason": rec.get("SkipReason", "") if outcome == "SKIPPED" else "",
                "ExitDate": exit_date,
                "ExitPrice": exit_price,
                "R": r_value,
                "Pnl_1_share": pnl,
                "RowType": "DETAIL",
                "Metric": "",
                "Value": "",
            }
        )
    return rows


def summary_rows(details: List[Dict[str, object]]) -> List[Dict[str, object]]:
    df = pd.DataFrame(details)
    if df.empty:
        metrics = {
            "Total signals": 0.0,
            "Executed signals": 0.0,
            "Skipped signals": 0.0,
            "Resolved signals": 0.0,
            "Unresolved signals": 0.0,
            "Wins": 0.0,
            "Losses": 0.0,
            "Realized total PnL (1 share)": 0.0,
        }
    else:
        executed = df[df["Outcome"] != "SKIPPED"]
        resolved = executed[executed["Outcome"].isin(["WIN", "LOSS"])]
        pnl_sum = pd.to_numeric(resolved["Pnl_1_share"], errors="coerce").fillna(0.0).sum()
        metrics = {
            "Total signals": float(len(df)),
            "Executed signals": float(len(executed)),
            "Skipped signals": float((df["Outcome"] == "SKIPPED").sum()),
            "Resolved signals": float(len(resolved)),
            "Unresolved signals": float((executed["Outcome"] == "UNRESOLVED").sum()),
            "Wins": float((executed["Outcome"] == "WIN").sum()),
            "Losses": float((executed["Outcome"] == "LOSS").sum()),
            "Realized total PnL (1 share)": float(pnl_sum),
        }

    rows = []
    for k, v in metrics.items():
        rows.append(
            {
                "Stock": "__SUMMARY__",
                "ImpulseDate": "",
                "Entry": "",
                "Stop": "",
                "Target": "",
                "Outcome": "",
                "SkipReason": "",
                "ExitDate": "",
                "ExitPrice": "",
                "R": "",
                "Pnl_1_share": "",
                "RowType": "SUMMARY",
                "Metric": k,
                "Value": v,
            }
        )
    return rows


def main() -> int:
    eligible = load_eligible_symbols(ELIGIBLE_PATH)
    _ = parse_partial_history_notes(NOTES_PATH)
    band_r = load_selected_band(BAND_SELECTION_PATH)

    yearly_rows: Dict[int, List[Dict[str, object]]] = {year: [] for year in YEARS_REPORT}

    for symbol in eligible:
        stock_df, status = load_stock_ohlc(symbol)
        if status != "OK":
            continue
        impulses = detect_impulse_events(stock_df)
        if impulses.empty:
            continue

        for year in YEARS_REPORT:
            rows = build_yearly_rows(symbol, stock_df, impulses, year, band_r)
            yearly_rows[year].extend(rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for year in YEARS_REPORT:
        details = sorted(yearly_rows[year], key=lambda r: (r["ImpulseDate"], r["Stock"]))
        out_rows = details + summary_rows(details)
        out_df = pd.DataFrame(out_rows)
        out_path = OUTPUT_DIR / f"per_signal_pnl_{year}.csv"
        out_df.to_csv(out_path, index=False)
        print(f"{out_path} rows={len(out_df)} details={len(details)}")

    print(f"Completed yearly per-signal P&L regeneration for {YEARS_REPORT[0]}-{YEARS_REPORT[-1]} (band_r={band_r}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
