# Portfolio Brief

## One-Line Positioning

Nifty Daily System is a deterministic daily trading scanner that translates a discretionary-looking market pattern into a governed, reproducible research-to-live workflow.

## Product Problem

Many retail traders want structured swing-trading setups but cannot monitor intraday markets or consistently convert chart observations into repeatable execution. This system narrows the problem to a daily, long-only NIFTY 50 scanner with fixed rules and manual end-of-day operation.

## Product Decisions

- Daily OHLC only to match a low-monitoring user workflow.
- NIFTY 50 universe only to keep liquidity and familiarity high.
- Long-only strategy design to simplify risk and user comprehension.
- Fixed entry, stop, and target at signal time to avoid discretionary trade management.
- Next-open entry validation to align backtest assumptions with practical EOD discovery.
- Explicit freshness checks before any live report is treated as actionable.

## Strategy Governance

The repository separates research, validation, production logic, configuration, and live scanning:

- `research/` holds experimental scripts and rejected variants.
- `strategies/` holds frozen executable model logic.
- `config/` holds selected model parameters and eligible symbols.
- `live/` holds the manual scanner and idempotent signal state.
- `docs/` records model state, workflow state, and operating protocol.

Parameter changes are intentionally gated by out-of-sample validation. The next-open entry band was selected from constrained OOS-only comparison across `0.15R`, `0.25R`, and `0.35R`.

## Evidence Snapshot

Current checked-in proof artifacts show:

- `46` symbols processed in suitability evaluation.
- `19` eligible symbols selected for live scanning.
- Selected entry band: `0.15R`.
- OOS band report: `850` executed trades for `0.15R`, pooled expectancy around `0.387R`, pooled profit factor around `1.67`.
- Yearly next-open report: `576` trades across `2017-2026`, about `44.97%` win rate.

## Evidence Disclosure

No live trades have been executed using this strategy, so this repository has no live track record and makes no claim about live profitability. The figures above are historical backtest and validation outputs.

The most decision-useful comparison is the OOS next-open band report for `2020-2025`: the selected `0.15R` band produced `850` executed trades, `727` skipped signals, `10` unresolved trades, `41.53%` pooled win rate, `0.3867R` pooled expectancy, `1.667` profit factor, and `324.83R` total resolved result across `46` symbols. The band was selected by expectancy first, then profit factor, executed trades, and lowest band; it was not the highest-total-R option. Readers can inspect the raw comparison in `output/phase4c_next_open_oos_band_report.csv`.

The annual report is a separate full-period view, not live performance: `2017-2026`, with partial `2026`, `576` trades, `259` winners, `312` losers, and `5` unresolved. These figures are model accounting under fixed-share assumptions and should be judged alongside the code, data policy, skipped signals, unresolved trades, costs, slippage, and yearly variation.

These numbers are evidence of process and reproducibility, not a performance promise.

## Product Management Signals

This project is meant to show:

- Turning an ambiguous trading idea into deterministic user-facing rules.
- Creating operating constraints before optimizing.
- Preserving rejected variants rather than hiding failed experiments.
- Designing for user trust through freshness gates, audit trails, and explicit state.
- Translating research into a usable manual workflow instead of stopping at a notebook.

## Demo Flow For Interviews

1. Start with `README.md` to explain the trader problem and system boundary.
2. Open `docs/WORKFLOW_MAP.md` to show research-to-live architecture.
3. Open `config/phase4c_next_open_band_selection.json` to show model governance.
4. Open `output/phase4c_next_open_oos_band_report.csv` to show OOS selection evidence.
5. Run `python3 scripts/run_validation.py --dry-run` to show deterministic orchestration.
6. Run `python3 scripts/run_live_scan.py` only after local market data is available.
