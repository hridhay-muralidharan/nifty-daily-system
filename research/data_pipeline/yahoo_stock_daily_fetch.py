from __future__ import annotations

import datetime as dt
import argparse
import time
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import requests


SYMBOL = "RELIANCE"
YAHOO_TICKER = "RELIANCE.NS"
YEAR = 2012

OUTPUT_PATH = Path("data") / "stocks" / SYMBOL / f"{SYMBOL}_{YEAR}.csv"

REQUEST_TIMEOUT = 20
RETRY_DELAYS_SEC = [1, 2, 4]

# Fixed schema for Yahoo equity daily candles.
OUTPUT_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "AdjClose",
    "Volume",
    "Source",
]


def year_bounds(year: int) -> Tuple[dt.date, dt.date]:
    return dt.date(year, 1, 1), dt.date(year, 12, 31)


def as_unix_seconds(d: dt.date) -> int:
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def try_fetch_yahoo(ticker: str, year: int) -> Tuple[Optional[pd.DataFrame], str]:
    start_date, end_date = year_bounds(year)
    period1 = as_unix_seconds(start_date)
    # Include Dec 31 by setting period2 to next day.
    period2 = as_unix_seconds(end_date + dt.timedelta(days=1))

    payload = None
    last_error = None
    yahoo_endpoints = [
        "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}",
        "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}",
    ]
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json,text/plain,*/*",
    }

    for endpoint in yahoo_endpoints:
        for delay in [0] + RETRY_DELAYS_SEC:
            if delay > 0:
                time.sleep(delay)
            try:
                resp = requests.get(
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
                resp.raise_for_status()
                payload = resp.json()
                break
            except Exception as exc:
                last_error = exc
        if payload is not None:
            break

    if payload is None:
        return None, f"Yahoo request failed after retries: {last_error}"

    result = payload.get("chart", {}).get("result")
    if not result:
        return None, "Yahoo response missing chart.result"

    series = result[0]
    timestamps = series.get("timestamp", [])
    quote = series.get("indicators", {}).get("quote", [{}])[0]
    adjclose = series.get("indicators", {}).get("adjclose", [{}])[0].get("adjclose", [])
    if not timestamps or not quote:
        return None, "Yahoo response missing timestamps/quote data"

    df = pd.DataFrame(
        {
            "Date": pd.to_datetime(timestamps, unit="s", utc=True).tz_convert(None),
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
        return None, "Yahoo returned no valid OHLC rows after cleaning"

    df["Date"] = df["Date"].dt.normalize()
    df = df.sort_values("Date").reset_index(drop=True)
    return df, "Yahoo fetch succeeded"


def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    for col in OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    ordered = df[OUTPUT_COLUMNS].copy()
    ordered["Date"] = pd.to_datetime(ordered["Date"]).dt.strftime("%Y-%m-%d")
    return ordered


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Yahoo-only daily stock fetch (pilot/scaling).")
    parser.add_argument("--symbol", default=SYMBOL, help="NSE symbol, e.g. RELIANCE")
    parser.add_argument("--ticker", default=YAHOO_TICKER, help="Yahoo ticker, e.g. RELIANCE.NS")
    parser.add_argument("--start-year", type=int, default=YEAR, help="Start year inclusive")
    parser.add_argument("--end-year", type=int, default=YEAR, help="End year inclusive")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.start_year > args.end_year:
        raise ValueError("start-year must be <= end-year")

    for year in range(args.start_year, args.end_year + 1):
        yahoo_df, yahoo_msg = try_fetch_yahoo(args.ticker, year)
        print(yahoo_msg)
        if yahoo_df is None:
            raise RuntimeError(f"Fetch failed for {args.symbol} {year}: {yahoo_msg}")

        final_df = enforce_schema(yahoo_df)
        output_path = Path("data") / "stocks" / args.symbol / f"{args.symbol}_{year}.csv"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        final_df.to_csv(output_path, index=False)
        print(f"Saved output: {output_path} ({len(final_df)} rows)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
