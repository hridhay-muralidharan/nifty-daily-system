# Nifty Daily System

Deterministic research-to-live trading system for current NIFTY 50 equities using daily OHLC candles.

This repository is built as a proof of work for two audiences:

- Traders who want to understand, clone, and adapt a rules-based daily scanner.
- Product and trading/investment teams who want to evaluate how the system was framed, validated, governed, and operationalized.

The system is intentionally conservative in scope: long-only, daily timeframe only, no intraday logic, no discretionary overrides, and no live order execution.

## What It Does

The current production candidate is `phase4c_momentum_2x_next_open`, a next-session-open execution variant of the Phase 4C momentum expansion model.

High-level mechanics:

- Detect bullish break-of-structure impulse candles from daily OHLC data.
- Define a fixed stop at the impulse low.
- Define a fixed target at `impulse high + 2 x impulse range`.
- Evaluate entry at the next session open, not at the already-closed signal candle.
- Allow entry only if next open is inside the frozen R-normalized entry band.
- Emit a manual end-of-day report; the repository does not place trades.

## Current Snapshot

The checked-in reports currently summarize:

- `46` NIFTY 50 symbols processed in suitability evaluation.
- `19` symbols in the eligible live universe.
- Selected next-open entry band: `0.15R`.
- OOS band-test winner by documented selection rule: highest pooled expectancy, then profit factor, then executed trades, then lowest band.
- Yearly next-open report period: `2017-2026`.
- Yearly next-open report totals: `576` trades, `259` winners, `312` losers, `5` unresolved, about `44.97%` win rate.

See:

- `output/phase4c_next_open_oos_band_report.csv`
- `output/stock_suitability_report.csv`
- `output/yearly_pnl_summary_next_open_2017_2026.csv`
- `config/phase4c_next_open_band_selection.json`
- `config/eligible_stocks.json`

## Backtest Evidence, Not A Live Track Record

I have not traded this strategy with real money. The repository therefore makes no claim of live profitability or execution performance. The figures below are historical backtest and validation outputs, included so readers can inspect the assumptions and make their own decision about cloning or modifying the system.

The strongest directly comparable validation artifact is the OOS next-open band report for `2020-2025`:

- Universe: `46` symbols with data.
- Tested entry band selected: `0.15R`.
- Executed trades: `850`; skipped signals: `727`; unresolved: `10`.
- Wins/losses: `353` / `487`; pooled win rate: `41.53%`.
- Pooled expectancy: `0.3867R`; pooled profit factor: `1.667`; total resolved result: `324.83R`.

The `0.15R` band was selected by the documented OOS rule using expectancy first, then profit factor, executed trades, and lowest band. It was not selected because it had the highest total R among the tested bands. This distinction is visible in [output/phase4c_next_open_oos_band_report.csv](output/phase4c_next_open_oos_band_report.csv).

The broader annual report covers `2017-2026`, with `2026` being partial in the checked-in snapshot: `576` trades, `259` winners, `312` losers, `5` unresolved, and approximately `44.97%` win rate. Its P&L is historical model accounting under the repository's fixed-share configuration, not a record of money actually traded. See [output/yearly_pnl_summary_next_open_2017_2026.csv](output/yearly_pnl_summary_next_open_2017_2026.csv).

Readers should inspect the model code, data assumptions, skipped trades, unresolved trades, yearly variation, and validation reports rather than treating these figures as a recommendation or promise. Costs, slippage, liquidity, taxes, corporate actions, data quality, and implementation behavior can materially change real outcomes.

## Repository Layout

- `strategies/` contains production strategy modules only.
- `research/` contains experiments, validation runners, and legacy phase scripts.
- `scripts/` contains deterministic workflow orchestrators.
- `live/` contains the manual end-of-day scanner and live-signal state handling.
- `config/` contains runtime configs and eligible-universe definitions.
- `output/` contains selected generated reports used for validation and proof review.
- `data/` is the expected local data location. Raw OHLC files are intentionally excluded from the public release by `.gitignore`.
- `docs/` contains canonical project state, model state, workflow maps, and release notes.

## Quick Start

For the complete clone-and-use path, read [docs/USER_GUIDE.md](docs/USER_GUIDE.md). For changing or optimizing the system, read [docs/OPTIMIZATION_GUIDE.md](docs/OPTIMIZATION_GUIDE.md).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run dry-run workflow checks:

```bash
python3 scripts/run_research.py --dry-run
python3 scripts/run_validation.py --dry-run
```

Fetch or refresh market data before running live or full validation workflows. See `data/README.md`.

Run the manual live scan:

```bash
python3 scripts/run_live_scan.py
```

The live scan writes:

- `output/2026_data_freshness_report.csv`
- `output/live_trade_report.csv`
- `live/live_signal_state.json`

The shortest practical user workflow is: install dependencies, rebuild permitted local OHLC data under `data/`, review the three config files, run the live scan after EOD, and inspect the freshness gate before the candidate report. The repository never places a broker order.

## Data Policy

Historical OHLC data is required to reproduce the research outputs, but raw market data may be subject to third-party terms. For a public GitHub release, this repository excludes raw CSV data under `data/` and keeps fetch/backfill scripts so users can rebuild the local data directory themselves.

Relevant scripts:

- `research/data_pipeline/yahoo_nifty50_backfill.py`
- `research/data_pipeline/yahoo_stock_daily_fetch.py`
- `live/update_2026_data.py`

## Product And Engineering Story

This project demonstrates:

- Problem framing: a daily scanner for traders who cannot monitor intraday setups.
- Scope control: NIFTY 50, daily candles, long-only, fixed entry/stop/target rules.
- Research discipline: legacy variants preserved, rejected variants documented, promotion gated by validation.
- Execution realism: next-open variant avoids assuming entry at a candle that has already closed.
- Operational design: freshness checks, idempotent live reports, explicit state, and simple manual workflow.
- Governance: no parameter mutation without documented OOS validation.

For a recruiter-facing summary, see `docs/PORTFOLIO_BRIEF.md`.

## Important Limitations

- This is a research and manual-scanning project, not investment advice.
- No live trades have been executed using this strategy; there is no live track record.
- Backtest and validation outputs are not guarantees of future performance.
- Brokerage costs, slippage, tax treatment, liquidity constraints, corporate-action handling, and execution failures require independent review before real capital use.
- The live scanner emits candidate reports only; it does not connect to a broker or place orders.

## Start Here For Maintainers

1. Read `docs/PROJECT_STATE.md`.
2. Read `docs/MODEL_STATE.md`.
3. Read `docs/WORKFLOW_MAP.md`.
4. Read `docs/LIVE_RUN_PROTOCOL.md` for the operator run checklist.
5. Check active tasks in `TODO.md`.

## Start Here For Researchers

1. Read [docs/OPTIMIZATION_GUIDE.md](docs/OPTIMIZATION_GUIDE.md).
2. Inspect `strategies/phase4c_momentum_2x_next_open/` as the frozen baseline.
3. Add experiments under `research/<strategy_name>/`.
4. Use `scripts/run_research.py` and `scripts/run_validation.py` to reproduce comparable outputs.
5. Promote changes only after independent OOS validation and live-scanner alignment.

## Public Release Checklist

Before uploading to GitHub, review `docs/PUBLIC_RELEASE_CHECKLIST.md`.
