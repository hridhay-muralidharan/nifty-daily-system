# RESEARCH LOG

Last updated: 2026-02-22

## Historical Findings (Preserved)
1. Phase 2 impulse filter isolated structurally stronger breakout candles.
2. Phase 3 showed most impulses continued structurally before deep retrace.
3. Phase 4A pullback monetization failed under deterministic rules.
4. Momentum continuation variants outperformed pullback variants.
5. Phase 4C (2x fixed target) became the selected production hypothesis after OOS validation.

## Current Program Shift
Repository scope is expanding from single-model research on index-level data to a multi-strategy, multi-instrument engine over current NIFTY 50 stocks.

## Research Governance (Mandatory)
- Research and production logic must remain separated.
- Parameter tuning is prohibited without OOS validation.
- Frozen Phase 4C production rules cannot be altered during operational rollout.
- Daily OHLC only; no intraday pathways.

## Strategy Isolation Policy
For each new long-only strategy:
- Create independent path in `research/<strategy_name>/`.
- Create independent production module in `strategies/<strategy_name>/`.
- Maintain separate validation reports and eligibility criteria.
- Do not reuse tuned thresholds across strategies without re-validation.

## Active Research/Execution Queue
- Documentation modernization (in progress).
- Repository re-architecture.
- NSE deterministic data expansion for all current NIFTY 50 stocks (2012-2025).
- Stock suitability test for frozen Phase 4C model.
- Eligible stock list generation.
- Manual EOD live scanner for frozen model signals.

## Limitations Tracked
- Transaction cost/slippage modeling pending.
- Overlap/portfolio interaction rules pending.
- Corporate action adjustment policy to be documented during data pipeline implementation.

