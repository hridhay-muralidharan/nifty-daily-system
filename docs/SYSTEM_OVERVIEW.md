# SYSTEM OVERVIEW

Last updated: 2026-02-22

## Objective
Build a deterministic daily trading engine for current NIFTY 50 stocks, supporting multiple long-only strategies with strict separation between research, validation, production, and live scanning.

## Core Engine Constraints
- Daily OHLC data only.
- No intraday logic.
- No discretionary decisions.
- Deterministic, reproducible outputs.
- Set-and-forget trade structures only (entry, stop, target).

## Model State
### Legacy baseline (archived)
Phase 4C - Momentum Expansion (2x fixed target):
- Entry = impulse close
- Stop = impulse low
- Target = ImpulseHigh + 2 x ImpulseRange

### Migration candidate (in progress)
Phase 4C - Next-Open Execution (2x fixed target):
- Signal detected at EOD on impulse candle.
- Trade entry evaluated at next trading-session open.
- Entry-band gate around impulse close (R-normalized).
- Hard deterministic skip states for invalid next-open gaps.

## Planned Operational Outputs
- `output/stock_suitability_report.csv`
- `config/eligible_stocks.json`
- `output/live_trade_report.csv`

## Execution Mode
Live component is manual trigger only (end-of-day scan). No automatic order execution.
