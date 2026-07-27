# Workflow Map

Last updated: 2026-02-22

## Purpose
Define deterministic workflow linkage between data, research, production strategy logic, validation, and live scanning.

## End-to-End Flow
1. Data ingestion (`data/`) provides daily OHLC inputs.
2. Research pipeline scripts generate structural events and model evaluation artifacts (`output/`).
   - Orchestrator: `scripts/run_research.py`
3. Frozen production model logic is extracted into `strategies/phase4c_momentum_2x/`:
   - `strategies/phase4c_momentum_2x/frozen_model.py`
4. Applicability evaluation produces:
   - `output/stock_suitability_report.csv`
   - `config/eligible_stocks.json`
   - Orchestrator: `scripts/run_validation.py`
5. Manual EOD scanner in `live/` consumes eligible stocks + frozen logic and outputs:
   - `output/live_trade_report.csv` (single file for current scan trade date; includes already-emitted + new valid signals for that date, with next-open entry-band metadata)
   - Orchestrator: `scripts/run_live_scan.py`
   - Readiness gate: `output/2026_data_freshness_report.csv` from `live/update_2026_data.py`

## Current Legacy Script Chain (Reference)
- `research/index_legacy_pipeline/phase1_bos_detector.py` -> `output/bos_events.csv`
- `research/index_legacy_pipeline/phase2_impulse_filter.py` -> `output/bos_impulse_events.csv`
- `research/index_legacy_pipeline/phase3_retest_tracker.py` -> `output/bos_retest_analysis.csv`
- `research/index_legacy_pipeline/phase4a_pullback_trade_simulator.py` -> `output/phase4_trade_results.csv` (rejected model)
- `research/index_legacy_pipeline/phase4b_momentum_1x_target_test.py` -> `output/phase4B_momentum_results.csv` (research comparator)
- `research/index_legacy_pipeline/phase4c_momentum_2x_target.py` -> `output/phase4C_momentum_2x_results.csv` (active frozen hypothesis)
- `research/index_legacy_pipeline/phase4c_out_of_sample_validation.py` -> IS/OOS validation output (terminal summary)
- `research/index_legacy_pipeline/phase4d_momentum_trailing_structure.py` -> `output/phase4D_momentum_trailing_results.csv` (research comparator)
- `research/index_legacy_pipeline/phase_pipeline_visualization_export.py` -> `output/phase_pipeline_visual_2022_onward.csv`

## Boundaries
- `research/`: experiments and validation scripts.
- `strategies/`: production-grade strategy logic only.
- `live/`: manual scanning and report generation only.

## Determinism Rules
- Daily OHLC only.
- Deterministic ordering and idempotent outputs.
- No discretionary overrides.
- No production parameter tuning without OOS validation.

## Session Bootstrap Checklist
1. Review `docs/PROJECT_STATE.md` and `docs/MODEL_STATE.md`.
2. Confirm active tasks in `TODO.md`.
3. Confirm eligible universe config in `config/eligible_stocks.json`.
4. Run only scripts relevant to the active phase.

## Public User Paths

- Clone and operate the frozen candidate: follow `docs/USER_GUIDE.md`, then `docs/LIVE_RUN_PROTOCOL.md`.
- Modify and evaluate a hypothesis: follow `docs/OPTIMIZATION_GUIDE.md`, keep experiments under `research/`, and do not edit frozen production logic until promotion criteria are met.


