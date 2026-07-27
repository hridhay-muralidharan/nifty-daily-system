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
REPORT_PATH = ROOT / "output" / "phase4c_next_open_oos_band_report.csv"
DECISION_PATH = ROOT / "config" / "phase4c_next_open_band_selection.json"

OOS_START = pd.Timestamp("2020-01-01")
OOS_END = pd.Timestamp("2025-12-31")
YEARS = list(range(2012, 2026))
BANDS = [0.15, 0.25, 0.35]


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
    impulses = bos[bos["ImpulseQualified"] == True][["Date", "ImpulseQualified"]].copy()
    return impulses.reset_index(drop=True)


def to_metric(value: float) -> float:
    if value == float("inf"):
        return 999999.0
    return float(value)


def choose_best_band(df: pd.DataFrame) -> float:
    ranked = df.sort_values(
        by=["PooledExpectancy", "PooledProfitFactor", "ExecutedTrades", "BandR"],
        ascending=[False, False, False, True],
    ).reset_index(drop=True)
    return float(ranked.loc[0, "BandR"])


def main() -> int:
    symbols = load_symbol_universe(SYMBOLS_PATH)
    partial_start_year = parse_partial_history_notes(NOTES_PATH)

    rows: List[Dict[str, object]] = []

    for band in BANDS:
        executed_total = 0
        skipped_total = 0
        wins_total = 0
        losses_total = 0
        unresolved_total = 0
        total_r = 0.0
        positive_r = 0.0
        negative_r = 0.0
        symbols_processed = 0
        symbols_with_data = 0

        for symbol in symbols:
            symbols_processed += 1
            stock_df, load_status, missing_years = load_stock_ohlc(symbol)
            if load_status != "OK":
                continue

            expected_start = partial_start_year.get(symbol, 2012)
            unexpected_missing = [y for y in missing_years if y >= expected_start]
            if unexpected_missing:
                # Keep behavior deterministic by not dropping symbol; this is audit-only context.
                pass

            impulses = detect_impulse_events(stock_df)
            if impulses.empty:
                continue

            symbols_with_data += 1
            oos_results = run_phase4c_next_open_on_period(
                stock_df,
                impulses,
                OOS_START,
                OOS_END,
                entry_band_r=band,
            )
            summary = summarize_results(oos_results)

            executed_total += int(summary["Executed trades"])
            skipped_total += int(summary["Skipped signals"])
            wins_total += int(summary["Wins"])
            losses_total += int(summary["Losses"])
            unresolved_total += int(summary["Unresolved"])
            total_r += float(summary["Total R accumulated"])

            executed_only = oos_results[oos_results["Outcome"] != "SKIPPED"].copy()
            positive_r += float(executed_only.loc[executed_only["R"] > 0, "R"].sum())
            negative_r += float(executed_only.loc[executed_only["R"] < 0, "R"].sum())

        resolved = wins_total + losses_total
        pooled_expectancy = (total_r / resolved) if resolved > 0 else 0.0
        pooled_profit_factor = (positive_r / abs(negative_r)) if negative_r != 0 else float("inf")
        pooled_win_rate = (wins_total / executed_total * 100.0) if executed_total > 0 else 0.0

        rows.append(
            {
                "BandR": band,
                "SymbolsProcessed": symbols_processed,
                "SymbolsWithData": symbols_with_data,
                "ExecutedTrades": executed_total,
                "SkippedSignals": skipped_total,
                "Wins": wins_total,
                "Losses": losses_total,
                "Unresolved": unresolved_total,
                "PooledWinRate": pooled_win_rate,
                "PooledExpectancy": pooled_expectancy,
                "PooledProfitFactor": to_metric(pooled_profit_factor),
                "TotalR": total_r,
            }
        )

    report_df = pd.DataFrame(rows).sort_values("BandR").reset_index(drop=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report_df.to_csv(REPORT_PATH, index=False)

    selected_band = choose_best_band(report_df)
    decision = {
        "model_variant": "phase4c_momentum_2x_next_open",
        "selection_scope": "OOS_only_2020_2025",
        "selection_rule": [
            "highest PooledExpectancy",
            "then highest PooledProfitFactor",
            "then highest ExecutedTrades",
            "then lowest BandR",
        ],
        "tested_bands_r": BANDS,
        "selected_band_r": selected_band,
        "entry_rule": "next_session_open_if_within_band",
        "skip_rules": [
            "next_open <= stop => SKIP_GAP_BELOW_STOP",
            "next_open >= target => SKIP_GAP_ABOVE_TARGET",
            "outside band => SKIP_OUTSIDE_ENTRY_BAND",
        ],
    }
    DECISION_PATH.parent.mkdir(parents=True, exist_ok=True)
    DECISION_PATH.write_text(json.dumps(decision, indent=2), encoding="utf-8")

    print(f"OOS band report: {REPORT_PATH} (rows={len(report_df)})")
    print(f"Frozen band selection: {DECISION_PATH} (selected_band_r={selected_band})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

