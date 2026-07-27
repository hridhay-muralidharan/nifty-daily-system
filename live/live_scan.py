from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Set

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
ELIGIBLE_PATH = ROOT / "config" / "eligible_stocks.json"
RISK_CONFIG_PATH = ROOT / "config" / "risk_config.json"
NEXT_OPEN_BAND_PATH = ROOT / "config" / "phase4c_next_open_band_selection.json"
OUTPUT_REPORT_PATH = ROOT / "output" / "live_trade_report.csv"
STATE_PATH = ROOT / "live" / "live_signal_state.json"
INDEX_2026_PATH = ROOT / "data" / "index" / "NIFTY 50-01-01-2026-to-31-12-2026.csv"
STOCKS_DIR = ROOT / "data" / "stocks"

OUTPUT_COLUMNS = [
    "Stock",
    "ImpulseDate",
    "Entry",
    "Stop",
    "Target",
    "Position size",
    "Risk per share",
    "R multiple to target",
    "Entry status",
    "Entry band R",
    "Entry lower band",
    "Entry upper band",
    "Model variant",
]


def load_stock_history(symbol: str) -> pd.DataFrame:
    symbol_dir = STOCKS_DIR / symbol
    if not symbol_dir.exists():
        return pd.DataFrame()

    frames: List[pd.DataFrame] = []
    for fp in sorted(symbol_dir.glob(f"{symbol}_*.csv")):
        df = pd.read_csv(fp)
        if not {"Date", "Open", "High", "Low", "Close"}.issubset(df.columns):
            continue
        x = df[["Date", "Open", "High", "Low", "Close"]].copy()
        x["Date"] = pd.to_datetime(x["Date"], errors="coerce")
        for c in ["Open", "High", "Low", "Close"]:
            x[c] = pd.to_numeric(x[c], errors="coerce")
        x = x.dropna(subset=["Date", "Open", "High", "Low", "Close"]).copy()
        frames.append(x)

    if not frames:
        return pd.DataFrame()

    out = pd.concat(frames, ignore_index=True)
    out = out.sort_values("Date").drop_duplicates(subset=["Date"]).reset_index(drop=True)
    return out


def detect_impulse_dates(df: pd.DataFrame) -> List[pd.Timestamp]:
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
    impulses = bos[cond][["Date"]].copy().sort_values("Date").reset_index(drop=True)
    return impulses["Date"].tolist()


def load_state() -> Dict[str, object]:
    if not STATE_PATH.exists():
        return {}
    try:
        payload = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            return payload
        return {}
    except Exception:
        return {}


def load_next_open_band() -> float:
    if not NEXT_OPEN_BAND_PATH.exists():
        raise FileNotFoundError(f"Missing next-open band config: {NEXT_OPEN_BAND_PATH}")
    payload = json.loads(NEXT_OPEN_BAND_PATH.read_text(encoding="utf-8"))
    selected = payload.get("selected_band_r")
    if selected is None:
        raise ValueError(f"selected_band_r missing in {NEXT_OPEN_BAND_PATH}")
    return float(selected)


def seed_emitted_from_current_report(emitted: Set[str]) -> Set[str]:
    """
    One-time compatibility seed:
    If prior state has no emitted_signals key, use current fresh report
    so same-day reruns do not re-emit immediately after policy transition.
    """
    if not OUTPUT_REPORT_PATH.exists():
        return emitted
    try:
        df = pd.read_csv(OUTPUT_REPORT_PATH)
    except Exception:
        return emitted
    if df.empty or not {"Stock", "ImpulseDate"}.issubset(df.columns):
        return emitted
    for _, row in df.iterrows():
        emitted.add(f"{str(row['Stock']).strip().upper()}|{str(row['ImpulseDate']).strip()}")
    return emitted


def save_state(summary: Dict[str, object], emitted: Set[str]) -> None:
    payload = {
        "last_updated_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "emitted_signals": sorted(emitted),
        **summary,
    }
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    eligible = sorted({str(s).strip().upper() for s in json.loads(ELIGIBLE_PATH.read_text())})
    band_r = load_next_open_band()
    risk_text = RISK_CONFIG_PATH.read_text(encoding="utf-8-sig").strip()
    if not risk_text:
        raise ValueError(f"Risk config is empty: {RISK_CONFIG_PATH}")
    risk_cfg: Dict[str, object] = json.loads(risk_text)
    mode = str(risk_cfg.get("position_sizing_mode", "fixed_shares")).strip().lower()
    if mode != "fixed_shares":
        raise ValueError("Only position_sizing_mode='fixed_shares' is supported in live_scan.py")
    shares_per_signal = int(risk_cfg.get("shares_per_signal", 1))
    if shares_per_signal < 1:
        raise ValueError("shares_per_signal must be >= 1")

    if not INDEX_2026_PATH.exists():
        raise FileNotFoundError(f"Missing index 2026 file: {INDEX_2026_PATH}")
    idx_df = pd.read_csv(INDEX_2026_PATH)
    idx_df.columns = [c.strip() for c in idx_df.columns]
    if "Date" not in idx_df.columns or idx_df.empty:
        raise ValueError("Index 2026 file is empty or missing Date column")
    trade_date = pd.to_datetime(idx_df["Date"], errors="coerce", format="%d-%b-%Y").dropna().max()
    if pd.isna(trade_date):
        raise ValueError("Unable to derive latest trade date from index 2026 file")
    trade_date = trade_date.normalize()
    state = load_state()
    emitted: Set[str] = set(state.get("emitted_signals", []))
    if "emitted_signals" not in state:
        emitted = seed_emitted_from_current_report(emitted)

    today_rows: List[Dict[str, object]] = []
    newly_emitted_count = 0

    for symbol in eligible:
        df = load_stock_history(symbol)
        if df.empty:
            continue

        impulses = detect_impulse_dates(df)
        if not impulses:
            continue

        for impulse_date in impulses:
            if impulse_date.year != 2026:
                continue
            key = f"{symbol}|{impulse_date.strftime('%Y-%m-%d')}"

            idx = df.index[df["Date"] == impulse_date]
            if len(idx) == 0:
                continue
            i = int(idx[0])
            impulse_high = float(df.loc[i, "High"])
            impulse_low = float(df.loc[i, "Low"])
            impulse_close = float(df.loc[i, "Close"])
            impulse_range = impulse_high - impulse_low
            if impulse_range <= 0:
                continue

            stop = impulse_low
            target = impulse_high + (2.0 * impulse_range)
            risk_per_share = impulse_close - stop
            if risk_per_share <= 0:
                continue
            lower_band = impulse_close - (band_r * risk_per_share)
            upper_band = impulse_close + (band_r * risk_per_share)
            pos_size = shares_per_signal
            r_to_target = (target - impulse_close) / risk_per_share

            row = {
                "Stock": symbol,
                "ImpulseDate": impulse_date.strftime("%Y-%m-%d"),
                "Entry": "",
                "Stop": round(stop, 6),
                "Target": round(target, 6),
                "Position size": pos_size,
                "Risk per share": round(risk_per_share, 6),
                "R multiple to target": round(r_to_target, 6),
                "Entry status": "PENDING_NEXT_OPEN_BAND_CHECK",
                "Entry band R": round(band_r, 6),
                "Entry lower band": round(lower_band, 6),
                "Entry upper band": round(upper_band, 6),
                "Model variant": "phase4c_momentum_2x_next_open",
            }
            if impulse_date.normalize() == trade_date:
                today_rows.append(row)
                if key not in emitted:
                    emitted.add(key)
                    newly_emitted_count += 1

    out_today = pd.DataFrame(today_rows, columns=OUTPUT_COLUMNS)
    if not out_today.empty:
        out_today = out_today.sort_values(["ImpulseDate", "Stock"]).reset_index(drop=True)
    OUTPUT_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    out_today.to_csv(OUTPUT_REPORT_PATH, index=False)

    save_state(
        {
            "scan_trade_date": trade_date.strftime("%Y-%m-%d"),
            "entry_band_r": band_r,
            "position_sizing_mode": mode,
            "shares_per_signal": shares_per_signal,
            "report_signals_count": int(len(out_today)),
            "newly_emitted_count": int(newly_emitted_count),
            "model_variant": "phase4c_momentum_2x_next_open",
        }
        ,
        emitted,
    )

    print(f"Live trade report: {OUTPUT_REPORT_PATH} (rows={len(out_today)})")
    print(f"State file: {STATE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
