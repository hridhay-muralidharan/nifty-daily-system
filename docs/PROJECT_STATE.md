# PROJECT STATE

Last updated: 2026-02-22

## Program Objective
Transition this repository from a single-model research project into a deterministic multi-strategy trading engine for NIFTY 50 equities using daily OHLC data only.

## Non-Negotiable Constraints
- Daily timeframe only.
- NIFTY 50 universe only.
- Long-only strategy design.
- Set-and-forget trade model: entry, stop, target fixed at signal time.
- Deterministic outputs and reproducible pipelines.
- No intraday logic.
- No indicator stacking.

## Model Governance Status
- Legacy baseline preserved: Phase 4C close-entry 2x target.
- Migration in progress: next-session-open executable variant with deterministic entry-band guard.
- Recalculation gates before promotion:
  1. OOS-only band test (+/-0.15R, +/-0.25R, +/-0.35R)
  2. Freeze one band
  3. Full rerun of suitability, eligibility, and annual P&L reports
  4. Live scanner alignment to same frozen rules

## Architecture Target
- `data/`
- `research/<strategy_name>/`
- `strategies/<strategy_name>/`
- `live/`
- `config/`
- `output/`
- `docs/` (state docs, log, and TODO)

## Separation Rules
- Research scripts and experimental logic stay under `research/`.
- Production strategy logic stays under `strategies/`.
- Live scanning uses production logic only; no experimental code paths.
- Validation artifacts and reports are versioned in `output/`.

## Governance
- Parameter tuning is disallowed without OOS validation.
- Historical research must be preserved.
- Frozen model logic must not be altered unless explicitly instructed.
