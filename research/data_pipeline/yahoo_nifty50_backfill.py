from __future__ import annotations

import argparse
import datetime as dt
import io
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import pandas as pd
import requests


NIFTY50_LIST_URLS = [
    "https://www.niftyindices.com/IndexConstituent/ind_nifty50list.csv",
    "https://niftyindices.com/IndexConstituent/ind_nifty50list.csv",
]
YAHOO_ENDPOINTS = [
    "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}",
    "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}",
]
REQUEST_TIMEOUT = 20
RETRY_DELAYS_SEC = [0, 1, 2, 4, 8]
OUTPUT_COLUMNS = ["Date", "Open", "High", "Low", "Close", "AdjClose", "Volume", "Source"]


@dataclass(frozen=True)
class Failure:
    symbol: str
    year: int
    ticker: str
    error: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Yahoo-based deterministic yearly backfill for current NIFTY 50 constituents."
    )
    parser.add_argument("--start-year", type=int, default=2012)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument(
        "--skip-symbol",
        action="append",
        default=[],
        help="Symbol to skip. Can be passed multiple times.",
    )
    parser.add_argument(
        "--symbols-file",
        default="",
        help="Optional CSV with a 'Symbol' column to override auto-fetch.",
    )
    return parser.parse_args()


def year_bounds(year: int) -> Tuple[dt.date, dt.date]:
    return dt.date(year, 1, 1), dt.date(year, 12, 31)


def as_unix_seconds(d: dt.date) -> int:
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def yahoo_ticker_from_symbol(symbol: str) -> str:
    return f"{symbol}.NS"


def fetch_current_nifty50_symbols(symbols_file: str) -> List[str]:
    if symbols_file:
        df = pd.read_csv(symbols_file)
    else:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            ),
            "Accept": "text/csv,application/csv,text/plain,*/*",
        }
        df = None
        last_error = "Unknown symbol list fetch error"
        for url in NIFTY50_LIST_URLS:
            for delay in RETRY_DELAYS_SEC:
                if delay > 0:
                    time.sleep(delay)
                try:
                    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT * 3)
                    response.raise_for_status()
                    df = pd.read_csv(io.StringIO(response.text))
                    break
                except Exception as exc:
                    last_error = str(exc)
            if df is not None:
                break

        if df is None:
            raise RuntimeError(f"Unable to fetch NIFTY 50 constituents CSV: {last_error}")

    if "Symbol" not in df.columns:
        raise ValueError("NIFTY 50 constituents source is missing required 'Symbol' column.")

    symbols = sorted({str(x).strip().upper() for x in df["Symbol"].dropna().tolist()})
    if not symbols:
        raise ValueError("No symbols found in constituents source.")
    return symbols


def fetch_yahoo_year(ticker: str, year: int) -> Tuple[Optional[pd.DataFrame], str]:
    start_date, end_date = year_bounds(year)
    period1 = as_unix_seconds(start_date)
    period2 = as_unix_seconds(end_date + dt.timedelta(days=1))

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json,text/plain,*/*",
    }

    last_error = "Unknown Yahoo fetch error"
    for endpoint in YAHOO_ENDPOINTS:
        for delay in RETRY_DELAYS_SEC:
            if delay > 0:
                time.sleep(delay)
            try:
                response = requests.get(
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
                if response.status_code == 429:
                    last_error = "Yahoo rate limited (429)"
                    time.sleep(5)
                    continue
                response.raise_for_status()
                payload = response.json()
            except Exception as exc:
                last_error = str(exc)
                continue

            result = payload.get("chart", {}).get("result")
            if not result:
                last_error = "Yahoo response missing chart.result"
                continue

            series = result[0]
            timestamps = series.get("timestamp", [])
            quote = series.get("indicators", {}).get("quote", [{}])[0]
            adjclose = series.get("indicators", {}).get("adjclose", [{}])[0].get("adjclose", [])
            if not timestamps or not quote:
                last_error = "Yahoo response missing timestamps/quote data"
                continue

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
                last_error = "No valid OHLC rows after cleanup"
                continue

            df["Date"] = df["Date"].dt.normalize()
            df = df.sort_values("Date").reset_index(drop=True)
            return df, "Yahoo fetch succeeded"

    return None, last_error


def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in OUTPUT_COLUMNS:
        if col not in out.columns:
            out[col] = pd.NA
    out = out[OUTPUT_COLUMNS].copy()
    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")
    return out


def main() -> int:
    args = parse_args()
    if args.start_year > args.end_year:
        raise ValueError("start-year must be <= end-year")

    skip = {s.strip().upper() for s in args.skip_symbol}
    symbols = fetch_current_nifty50_symbols(args.symbols_file)
    symbols = [s for s in symbols if s not in skip]

    failures: List[Failure] = []
    written = 0
    skipped_existing = 0

    for symbol in symbols:
        ticker = yahoo_ticker_from_symbol(symbol)
        for year in range(args.start_year, args.end_year + 1):
            output_path = Path("data") / "stocks" / symbol / f"{symbol}_{year}.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)

            if output_path.exists() and not args.overwrite:
                skipped_existing += 1
                print(f"[SKIP] {symbol} {year} exists")
                continue

            df, msg = fetch_yahoo_year(ticker, year)
            if df is None:
                failures.append(Failure(symbol=symbol, year=year, ticker=ticker, error=msg))
                print(f"[FAIL] {symbol} {year}: {msg}")
                continue

            out = enforce_schema(df)
            out.to_csv(output_path, index=False)
            written += 1
            print(f"[OK] {symbol} {year} -> {output_path} ({len(out)} rows)")

    failures_path = Path("output") / "data_download_failures.csv"
    failures_path.parent.mkdir(parents=True, exist_ok=True)
    if failures:
        fail_df = pd.DataFrame(
            [
                {
                    "Symbol": f.symbol,
                    "Year": f.year,
                    "Ticker": f.ticker,
                    "Error": f.error,
                }
                for f in failures
            ]
        ).sort_values(["Symbol", "Year"]).reset_index(drop=True)
        fail_df.to_csv(failures_path, index=False)
    else:
        pd.DataFrame(columns=["Symbol", "Year", "Ticker", "Error"]).to_csv(
            failures_path, index=False
        )

    print("Backfill complete.")
    print(f"Symbols processed: {len(symbols)}")
    print(f"Files written: {written}")
    print(f"Files skipped (already existed): {skipped_existing}")
    print(f"Failures: {len(failures)}")
    print(f"Failure report: {failures_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
