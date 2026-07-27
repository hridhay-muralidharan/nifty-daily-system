# Data Directory

This directory is the expected local location for market data.

Raw historical OHLC CSV files are intentionally ignored for public GitHub release because market data may be subject to third-party redistribution terms. Clone users should rebuild data locally from their own permitted source.

## Expected Layout

```text
data/
  index/
    NIFTY 50-01-01-2026-to-31-12-2026.csv
  stocks/
    RELIANCE/
      RELIANCE_2026.csv
```

## Backfill Helpers

Current helper scripts use Yahoo-style public chart endpoints:

```bash
python3 research/data_pipeline/yahoo_nifty50_backfill.py --start-year 2012 --end-year 2025
python3 research/data_pipeline/yahoo_stock_daily_fetch.py --symbol RELIANCE --ticker RELIANCE.NS --start-year 2026 --end-year 2026
```

For live scanning, run:

```bash
python3 scripts/run_live_scan.py
```

That command refreshes 2026 data for the eligible universe before generating the live report.
