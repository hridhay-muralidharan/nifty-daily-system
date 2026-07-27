# User Guide

This guide covers the two supported ways to use the repository:

1. Run the frozen daily scanner as a trader.
2. Explore and validate a modified strategy as a researcher.

The repository is a research and manual-scanning system. It does not place broker orders.

There is no live track record: the strategy has not been traded with real money. Any performance figures in the README and checked-in CSVs are historical backtest or validation results, not realized returns.

## 1. Clone And Install

```bash
git clone <repository-url>
cd nifty_daily_system
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and use `python` in place of `python3`.

Confirm the workflow is wired correctly:

```bash
python3 scripts/run_research.py --dry-run
python3 scripts/run_validation.py --dry-run
```

## 2. Prepare Data

The public repository does not redistribute raw market data. Obtain data from a source whose terms permit your use, then place it under the layout described in [data/README.md](../data/README.md).

For the included Yahoo-style helpers:

```bash
python3 research/data_pipeline/yahoo_nifty50_backfill.py --symbols-file config/nifty50_symbols_user.csv --start-year 2012 --end-year 2025
python3 research/data_pipeline/yahoo_stock_daily_fetch.py --symbol RELIANCE --ticker RELIANCE.NS --start-year 2026 --end-year 2026
```

The first command rebuilds the repository's configured 46-symbol research universe. The second is a one-symbol example for manually refreshing a stock. The live workflow refreshes the current eligible universe for 2026 automatically. Review `config/data_availability_notes.md` when a symbol is missing or has incomplete history.

## 3. Run The Frozen System

The current candidate is `phase4c_momentum_2x_next_open`:

- A daily impulse candle creates a candidate.
- Stop is the impulse low.
- Target is impulse high plus two impulse ranges.
- Entry is at the next session open only when it passes the frozen entry-band and gap checks.

Before operating it, review:

- `config/eligible_stocks.json`
- `config/risk_config.json`
- `config/phase4c_next_open_band_selection.json`
- [docs/LIVE_RUN_PROTOCOL.md](LIVE_RUN_PROTOCOL.md)

Run the end-of-day workflow from the repository root:

```bash
python3 scripts/run_live_scan.py
```

Inspect these files before taking any action:

- `output/2026_data_freshness_report.csv`: data readiness gate; any non-OK status needs review.
- `output/live_trade_report.csv`: next-session candidates, not completed entries.
- `live/live_signal_state.json`: scan date and idempotency state.

The report's `Entry status` is expected to be `PENDING_NEXT_OPEN_BAND_CHECK`. The next open must still be checked against the reported band. Treat the report as decision support, not an order instruction.

## 4. Reproduce Research And Validation

Run the full legacy research chain:

```bash
python3 scripts/run_research.py
```

Run validation and regenerate the checked-in suitability and P&L reports:

```bash
python3 scripts/run_validation.py
```

For a smaller iteration, use pipeline boundaries. For example:

```bash
python3 scripts/run_research.py --from-step phase1_bos --to-step phase4c_momentum_2x
```

Outputs are written to `output/`. Some generated operational files are ignored by Git; see [output/README.md](../output/README.md).

## 5. Where To Make Changes

- Change the frozen production rules only in `strategies/<strategy_name>/` after the experiment has been validated.
- Put new hypotheses and experiments in `research/<strategy_name>/`.
- Put universe, risk, and frozen selection decisions in `config/`.
- Keep generated reports in `output/`; do not hand-edit them as evidence.
- Keep live orchestration in `live/` and `scripts/`; live code must import production strategy modules, not research experiments.

Read [docs/OPTIMIZATION_GUIDE.md](OPTIMIZATION_GUIDE.md) before modifying entry, stop, target, universe, or risk behavior.

## 6. Common Failure Modes

- Missing data: rebuild `data/` from a permitted source and check the expected filenames and columns.
- Stale data: do not act on the live report until the freshness report is reviewed.
- Empty live report: this can mean there were no valid signals, all candidates were skipped, or the universe/data is incomplete; inspect the freshness report and scanner logs.
- Changed results: record the data source, date range, config values, code revision, and validation period before comparing runs.

This project is not investment advice. Review costs, slippage, liquidity, taxes, corporate actions, and execution risk independently before using capital.
