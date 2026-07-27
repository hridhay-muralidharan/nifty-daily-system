# MODEL STATE

Last updated: 2026-02-22

## Active Baseline Model
Phase 4C - 2x Fixed Target (Legacy Baseline, preserved for traceability)

## Legacy Baseline Trade Definition
- Entry: impulse close
- Stop: impulse low
- Target: ImpulseHigh + 2 x ImpulseRange

This baseline remains archived for historical comparability of prior reports.

## Migration In Progress (To Be Frozen After OOS Band Test)
Candidate production hypothesis: Phase 4C - Next-Open Execution with 2x Fixed Target (`phase4c_momentum_2x_next_open`)

Deterministic executable rules:
- Signal candle remains the impulse candle found at EOD.
- Entry reference candle is next trading session open (not impulse close).
- Define `R = impulse_close - impulse_low`.
- Entry allowed only when next open is within entry band around impulse close.
- Initial default band under evaluation: +/-0.25R.
- Constrained OOS-only band comparison: +/-0.15R, +/-0.25R, +/-0.35R.
- Hard skip conditions:
  - `next_open <= stop` -> `SKIP_GAP_BELOW_STOP`
  - `next_open >= target` -> `SKIP_GAP_ABOVE_TARGET`
  - open outside frozen band -> `SKIP_OUTSIDE_ENTRY_BAND`

## Freeze Policy
- No target multiplier tuning.
- No entry/stop/target mutation after new variant freeze.
- Band selection must be justified on OOS results only and then frozen.
- No additional optimization without explicit validation mandate.

## Validation Snapshot
- Legacy close-entry reports exist for 2017-2026 and remain archived.
- Next-open full recomputation is pending tasks T090-T093.

## Research Variants (Not Production)
- Phase 4A pullback model: rejected.
- Phase 4B 1x fixed target: research comparator only.
- Phase 4D trailing structure: research comparator only.

## Promotion Rule for Any Future Strategy
A strategy may be promoted only after independent IS/OOS validation with documented acceptance criteria and no cross-contamination from other strategy parameters.
