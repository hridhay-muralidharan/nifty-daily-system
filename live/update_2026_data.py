from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path
from typing import List, Optional, Tuple

import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[1]
ELIGIBLE_PATH = ROOT / "config" / "eligible_stocks.json"
INDEX_2026_PATH = ROOT / "data" / "index" / "NIFTY 50-01-01-2026-to-31-12-2026.csv"
STOCKS_DIR = ROOT / "data" / "stocks"
FRESHNESS_REPORT_PATH = ROOT / "output" / "2026_data_freshness_report.csv"

REQUEST_TIMEOUT = 20
RETRY_DELAYS_SEC = [0, 1, 2, 4, 8]
YAHOO_ENDPOINTS = [
    "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}",
    "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}",
]

STOCK_COLUMNS = ["Date", "Open", "High", "Low", "Close", "AdjClose", "Volume", "Source"]
INDEX_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Shares Traded", "Turnover (₹ Cr)", "Source"]


def as_unix_seconds(d: dt.date) -> int:
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def fetch_yahoo_daily(ticker: str, start: dt.date, end: dt.date) -> Tuple[Optional[pd.DataFrame], str]:
    period1 = as_unix_seconds(start)
    period2 = as_unix_seconds(end + dt.timedelta(days=1))
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json,text/plain,*/*",
    }

    last_error = "Unknown Yahoo error"
    for endpoint in YAHOO_ENDPOINTS:
        for delay in RETRY_DELAYS_SEC:
            if delay > 0:
                time.sleep(delay)
            try:
                r = requests.get(
                    endpoint.format(ticker=ticker),
                    params={
                        "period1": period1,
                        "period2": period2,
                        "interval": "1d",
                        "events": "history",
                        "includeAdjustedClose": "true",
                    },
                    headers=headers,
                    timeout=REQUEST_TIMEOUT,
                )
                if r.status_code == 429:
                    last_error = "Yahoo rate limited (429)"
                    time.sleep(5)
                    continue
                r.raise_for_status()
                payload = r.json()
            except Exception as exc:
                last_error = str(exc)
                continue

            result = payload.get("chart", {}).get("result")
            if not result:
                last_error = "Missing chart.result"
                continue
            series = result[0]
            ts = series.get("timestamp", [])
            quote = series.get("indicators", {}).get("quote", [{}])[0]
            adjclose = series.get("indicators", {}).get("adjclose", [{}])[0].get("adjclose", [])
            if not ts or not quote:
                last_error = "Missing timestamps/quote"
                continue
            df = pd.DataFrame(
                {
                    "Date": pd.to_datetime(ts, unit="s", utc=True).tz_convert(None).normalize(),
                    "Open": quote.get("open"),
                    "High": quote.get("high"),
                    "Low": quote.get("low"),
                    "Close": quote.get("close"),
                    "AdjClose": adjclose if adjclose else quote.get("close"),
                    "Volume": quote.get("volume"),
                    "Source": "YAHOO",
                }
            )
            df = df.dropna(subset=["Open", "High", "Low", "Close"]).copy()
            if df.empty:
                last_error = "No valid OHLC rows"
                continue
            df = df.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
            return df, "OK"

    return None, last_error


def upsert_csv(path: Path, incoming: pd.DataFrame, columns: List[str], date_fmt: str) -> int:
    if path.exists():
        existing = pd.read_csv(path)
    else:
        existing = pd.DataFrame(columns=columns)

    for c in columns:
        if c not in existing.columns:
            existing[c] = pd.NA
        if c not in incoming.columns:
            incoming[c] = pd.NA

    merged = pd.concat([existing[columns], incoming[columns]], ignore_index=True)
    merged["Date"] = pd.to_datetime(merged["Date"], errors="coerce")
    merged = merged.dropna(subset=["Date"]).copy()
    merged = merged.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
    merged["Date"] = merged["Date"].dt.strftime(date_fmt)

    before = len(existing.dropna(subset=["Date"])) if "Date" in existing.columns else 0
    after = len(merged)
    path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(path, index=False)
    return max(after - before, 0)


def latest_date_from_csv(path: Path) -> Optional[pd.Timestamp]:
    if not path.exists():
        return None
    df = pd.read_csv(path)
    if "Date" not in df.columns or df.empty:
        return None
    d = pd.to_datetime(df["Date"], errors="coerce").dropna()
    if d.empty:
        return None
    return d.max()


def main() -> int:
    today = dt.date.today()
    start_2026 = dt.date(2026, 1, 1)

    eligible = json.loads(ELIGIBLE_PATH.read_text(encoding="utf-8"))
    eligible = sorted({str(s).strip().upper() for s in eligible})

    # T079: index 2026 bootstrap/upsert
    idx_df, idx_msg = fetch_yahoo_daily("^NSEI", start_2026, today)
    if idx_df is None:
        raise RuntimeError(f"Index fetch failed: {idx_msg}")
    idx_write = pd.DataFrame(
        {
            "Date": idx_df["Date"],
            "Open": idx_df["Open"],
            "High": idx_df["High"],
            "Low": idx_df["Low"],
            "Close": idx_df["Close"],
            "Shares Traded": pd.NA,
            "Turnover (₹ Cr)": pd.NA,
            "Source": "YAHOO",
        }
    )
    idx_added = upsert_csv(INDEX_2026_PATH, idx_write, INDEX_COLUMNS, "%d-%b-%Y")
    print(f"[INDEX] Upsert complete: {INDEX_2026_PATH} (added_rows={idx_added})")

    # T080/T081: eligible stocks 2026 bootstrap/upsert
    total_added = 0
    for symbol in eligible:
        ticker = f"{symbol}.NS"
        df, msg = fetch_yahoo_daily(ticker, start_2026, today)
        if df is None:
            print(f"[FAIL] {symbol}: {msg}")
            continue
        stock_path = STOCKS_DIR / symbol / f"{symbol}_2026.csv"
        add = upsert_csv(stock_path, df, STOCK_COLUMNS, "%Y-%m-%d")
        total_added += add
        print(f"[STOCK] {symbol} upserted (added_rows={add})")

    # T082: freshness validation
    freshness_rows = []
    max_staleness_days = 7
    idx_latest = latest_date_from_csv(INDEX_2026_PATH)
    if idx_latest is not None:
        lag = (pd.Timestamp(today) - idx_latest.normalize()).days
        freshness_rows.append(
            {
                "Dataset": "INDEX",
                "Symbol": "NIFTY50",
                "FilePath": str(INDEX_2026_PATH.relative_to(ROOT)),
                "LatestDate": idx_latest.strftime("%Y-%m-%d"),
                "DaysLag": lag,
                "Status": "OK" if lag <= max_staleness_days else "STALE",
            }
        )
    else:
        freshness_rows.append(
            {
                "Dataset": "INDEX",
                "Symbol": "NIFTY50",
                "FilePath": str(INDEX_2026_PATH.relative_to(ROOT)),
                "LatestDate": "",
                "DaysLag": 9999,
                "Status": "MISSING",
            }
        )

    for symbol in eligible:
        p = STOCKS_DIR / symbol / f"{symbol}_2026.csv"
        latest = latest_date_from_csv(p)
        if latest is None:
            freshness_rows.append(
                {
                    "Dataset": "STOCK",
                    "Symbol": symbol,
                    "FilePath": str(p.relative_to(ROOT)),
                    "LatestDate": "",
                    "DaysLag": 9999,
                    "Status": "MISSING",
                }
            )
            continue
        lag = (pd.Timestamp(today) - latest.normalize()).days
        freshness_rows.append(
            {
                "Dataset": "STOCK",
                "Symbol": symbol,
                "FilePath": str(p.relative_to(ROOT)),
                "LatestDate": latest.strftime("%Y-%m-%d"),
                "DaysLag": lag,
                "Status": "OK" if lag <= max_staleness_days else "STALE",
            }
        )

    freshness_df = pd.DataFrame(freshness_rows).sort_values(["Dataset", "Symbol"]).reset_index(drop=True)
    FRESHNESS_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    freshness_df.to_csv(FRESHNESS_REPORT_PATH, index=False)
    stale_count = (freshness_df["Status"] != "OK").sum()
    print(f"[FRESHNESS] Report: {FRESHNESS_REPORT_PATH} (issues={int(stale_count)})")
    print(f"[SUMMARY] Symbols processed={len(eligible)}, stock_rows_added={total_added}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

