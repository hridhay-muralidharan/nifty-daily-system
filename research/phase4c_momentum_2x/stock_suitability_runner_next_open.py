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

from strategies.phase4c_momentum_2x_next_open import (
    run_phase4c_next_open_on_period,
    summarize_results,
)

STOCKS_DIR = ROOT / "data" / "stocks"
SYMBOLS_PATH = ROOT / "config" / "nifty50_symbols_user.csv"
NOTES_PATH = ROOT / "config" / "data_availability_notes.md"
BAND_SELECTION_PATH = ROOT / "config" / "phase4c_next_open_band_selection.json"
REPORT_PATH = ROOT / "output" / "stock_suitability_report.csv"
ELIGIBLE_PATH = ROOT / "config" / "eligible_stocks.json"

IS_START = pd.Timestamp("2012-01-01")
IS_END = pd.Timestamp("2019-12-31")
OOS_START = pd.Timestamp("2020-01-01")
OOS_END = pd.Timestamp("2025-12-31")
YEARS = list(range(2012, 2026))


def parse_partial_history_notes(path: Path) -> Dict[str, int]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"-\s+([A-Z0-9&\-]+):\s+data starts after\s+(\d{4})", re.IGNORECASE)
    out: Dict[str, int] = {}
    for m in pattern.finditer(text):
        out[m.group(1).upper()] = int(m.group(2)) + 1
    return out


def load_symbol_universe(path: Path) -> List[str]:
    df = pd.read_csv(path)
    if "Symbol" not in df.columns:
        raise ValueError("config/nifty50_symbols_user.csv must include 'Symbol' column")
    return sorted(df["Symbol"].dropna().astype(str).str.strip().str.upper().unique())


def load_stock_ohlc(symbol: str) -> Tuple[pd.DataFrame, str, List[int]]:
    symbol_dir = STOCKS_DIR / symbol
    if not symbol_dir.exists():
        return pd.DataFrame(), "MISSING_SYMBOL_FOLDER", YEARS.copy()

    frames: List[pd.DataFrame] = []
    missing_years: List[int] = []

    for year in YEARS:
        file_path = symbol_dir / f"{symbol}_{year}.csv"
        if not file_path.exists():
            missing_years.append(year)
            continue

        dfy = pd.read_csv(file_path)
        expected_cols = ["Date", "Open", "High", "Low", "Close"]
        for col in expected_cols:
            if col not in dfy.columns:
                raise ValueError(f"{file_path} missing required column '{col}'")

        dfx = dfy[expected_cols].copy()
        for col in ["Open", "High", "Low", "Close"]:
            dfx[col] = pd.to_numeric(dfx[col], errors="coerce")
        dfx = dfx.dropna(subset=["Date", "Open", "High", "Low", "Close"]).copy()
        frames.append(dfx)

    if not frames:
        return pd.DataFrame(), "NO_YEAR_FILES", missing_years

    df = pd.concat(frames, ignore_index=True)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).copy()
    df = df.sort_values("Date").drop_duplicates(subset=["Date"]).reset_index(drop=True)
    return df, "OK", missing_years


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
    bos["ImpulseQualified"] = False
    cond = (
        bos["AvgBody10"].notna()
        & (bos["Body"] >= 1.5 * bos["AvgBody10"])
        & (bos["CloseLocation"] >= 0.75)
    )
    bos.loc[cond, "ImpulseQualified"] = True
    return bos[bos["ImpulseQualified"] == True][["Date", "ImpulseQualified"]].reset_index(drop=True)


def to_metric(summary: Dict[str, float], key: str) -> float:
    v = summary.get(key, 0.0)
    if v == float("inf"):
        return 999999.0
    return float(v)


def read_selected_band(path: Path) -> float:
    if not path.exists():
        raise FileNotFoundError(f"Missing frozen band selection: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    selected = payload.get("selected_band_r")
    if selected is None:
        raise ValueError(f"selected_band_r missing in {path}")
    return float(selected)


def main() -> int:
    symbols = load_symbol_universe(SYMBOLS_PATH)
    partial_start_year = parse_partial_history_notes(NOTES_PATH)
    band_r = read_selected_band(BAND_SELECTION_PATH)

    rows: List[Dict[str, object]] = []

    for symbol in symbols:
        stock_df, load_status, missing_years = load_stock_ohlc(symbol)
        if load_status != "OK":
            rows.append(
                {
                    "Symbol": symbol,
                    "BandR": band_r,
                    "Total trades": 0,
                    "IS expectancy": 0.0,
                    "OOS expectancy": 0.0,
                    "IS PF": 0.0,
                    "OOS PF": 0.0,
                    "IS win rate": 0.0,
                    "OOS win rate": 0.0,
                    "IS skipped": 0,
                    "OOS skipped": 0,
                    "LoadStatus": load_status,
                    "UnexpectedMissingYears": ",".join(map(str, missing_years)),
                }
            )
            continue

        expected_start = partial_start_year.get(symbol, 2012)
        unexpected_missing = [y for y in missing_years if y >= expected_start]

        impulses = detect_impulse_events(stock_df)
        if impulses.empty:
            rows.append(
                {
                    "Symbol": symbol,
                    "BandR": band_r,
                    "Total trades": 0,
                    "IS expectancy": 0.0,
                    "OOS expectancy": 0.0,
                    "IS PF": 0.0,
                    "OOS PF": 0.0,
                    "IS win rate": 0.0,
                    "OOS win rate": 0.0,
                    "IS skipped": 0,
                    "OOS skipped": 0,
                    "LoadStatus": "NO_IMPULSES",
                    "UnexpectedMissingYears": ",".join(map(str, unexpected_missing)),
                }
            )
            continue

        is_results = run_phase4c_next_open_on_period(stock_df, impulses, IS_START, IS_END, band_r)
        oos_results = run_phase4c_next_open_on_period(stock_df, impulses, OOS_START, OOS_END, band_r)
        full_results = run_phase4c_next_open_on_period(stock_df, impulses, IS_START, OOS_END, band_r)

        is_summary = summarize_results(is_results)
        oos_summary = summarize_results(oos_results)
        full_summary = summarize_results(full_results)

        rows.append(
            {
                "Symbol": symbol,
                "BandR": band_r,
                "Total trades": int(full_summary["Executed trades"]),
                "IS expectancy": float(is_summary.get("Expectancy", 0.0)),
                "OOS expectancy": float(oos_summary.get("Expectancy", 0.0)),
                "IS PF": to_metric(is_summary, "Profit factor"),
                "OOS PF": to_metric(oos_summary, "Profit factor"),
                "IS win rate": float(is_summary.get("Win rate", 0.0)),
                "OOS win rate": float(oos_summary.get("Win rate", 0.0)),
                "IS skipped": int(is_summary.get("Skipped signals", 0)),
                "OOS skipped": int(oos_summary.get("Skipped signals", 0)),
                "LoadStatus": "OK",
                "UnexpectedMissingYears": ",".join(map(str, unexpected_missing)),
            }
        )

    report_df = pd.DataFrame(rows).sort_values("Symbol").reset_index(drop=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report_df.to_csv(REPORT_PATH, index=False)

    eligible = report_df[
        (report_df["OOS expectancy"] >= 0.4)
        & (report_df["OOS PF"] >= 1.8)
        & (report_df["Total trades"] >= 25)
        & (report_df["LoadStatus"] == "OK")
    ]["Symbol"].tolist()
    eligible = sorted(eligible)

    ELIGIBLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    ELIGIBLE_PATH.write_text(json.dumps(eligible, indent=2), encoding="utf-8")

    print(f"Frozen band_r: {band_r}")
    print(f"Suitability report: {REPORT_PATH} (rows={len(report_df)})")
    print(f"Eligible stocks: {ELIGIBLE_PATH} (count={len(eligible)})")
    flagged = report_df[report_df["UnexpectedMissingYears"].astype(str).str.len() > 0]
    print(f"Symbols with unexpected missing years: {len(flagged)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

