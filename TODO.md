# TODO

Last updated: 2026-02-22

## Legend
- [OPEN] Not started
- [IN PROGRESS] Actively being worked
- [COMPLETED] Finished and verified

## Core Transition Program

- [IN PROGRESS] T001 - Initialize persistent TODO system and maintain status transitions for all assigned/self-created tasks.
- [OPEN] T002 - Keep historical task record immutable (no deletion of historical tasks; append-only progress updates).

## Data Expansion (NSE official, daily OHLC only)

- [COMPLETED] T010A - Pilot data fetch completed for RELIANCE 2012 using NSE-first with Yahoo fallback; output validated at `data/stocks/RELIANCE/RELIANCE_2012.csv` (2026-02-22).
- [COMPLETED] T010B - Scaled validated Yahoo-only pattern for RELIANCE across 2013-2025 with separate yearly files (2026-02-22).


- [IN PROGRESS] T010 - Executing deterministic Yahoo-based data acquisition for all current NIFTY 50 constituents (2012-2025).
- [IN PROGRESS] T011 - Implemented retry/backoff and deterministic yearly output normalization for Yahoo stock fetch path (partial scope complete).
- [IN PROGRESS] T012 - Built yearly per-symbol storage pipeline at `data/stocks/SYMBOL/SYMBOL_YYYY.csv` and validated on RELIANCE 2012-2025.
- [OPEN] T013 - Validate schema constraints: daily timeframe, OHLC fields, no intraday records.
- [OPEN] T014 - Add reproducibility checks (idempotent rerun behavior and stable file naming).

## Frozen Strategy Applicability (Phase 4C - 2x Fixed Target)

- [COMPLETED] T020 - Implemented stock-wise applicability runner using frozen production model with deterministic symbol-loop execution and partial-history guard:
  - Entry = impulse close
  - Stop = impulse low
  - Target = ImpulseHigh + 2 x ImpulseRange
- [COMPLETED] T021 - Enforced split windows: IS = 2012-2019, OOS = 2020-2025 (2026-02-22).
- [COMPLETED] T022 - Generated `output/stock_suitability_report.csv` with required metrics per stock (2026-02-22):
  - Total trades
  - IS expectancy
  - OOS expectancy
  - IS PF
  - OOS PF
  - IS win rate
  - OOS win rate
- [COMPLETED] T023 - Applied eligibility filters:
  - OOS expectancy >= 0.4R
  - OOS PF >= 1.8
  - Total trades >= 25
- [COMPLETED] T024 - Exported eligible symbols to `config/eligible_stocks.json` (2026-02-22).

## Live Scanner (manual EOD trigger, deterministic)

- [COMPLETED] T030 - Created `live/live_scan.py` for manual end-of-day execution only (2026-02-22).
- [COMPLETED] T031 - Scanner pipeline pulls latest daily OHLC for eligible stocks via `live/update_2026_data.py` (2026-02-22).
- [COMPLETED] T032 - Implemented frozen 2x model signal detection logic in live scan without parameter changes (2026-02-22).
- [COMPLETED] T033 - Detect newly formed impulse signals and output `output/live_trade_report.csv` with required fields (2026-02-22):
  - Stock
  - ImpulseDate
  - Entry
  - Stop
  - Target
  - Position size (risk % config)
  - Risk per share
  - R multiple to target
- [COMPLETED] T034 - Ensured deterministic output ordering and state-tracked idempotent signal emission (2026-02-22).

## Multi-Strategy Expansion Framework

- [OPEN] T040 - Create `strategies/` architecture for independent long-only strategy modules (NIFTY 50, daily OHLC, set-and-forget).
- [OPEN] T041 - Establish strategy isolation guardrails: no parameter cross-contamination.
- [OPEN] T042 - Define repeatable research-validation-production workflow template for each new strategy.

- [COMPLETED] T058 - Moved execution scripts into `scripts/` and updated references (`scripts/run_research.py`, `scripts/run_validation.py`) (2026-02-22).
un_validation.py).
- [COMPLETED] T059 - Moved legacy phase scripts to `research/index_legacy_pipeline/` and updated orchestrator paths (2026-02-22).
- [COMPLETED] T060A - Moved Yahoo fetch script to `research/data_pipeline/yahoo_stock_daily_fetch.py` (2026-02-22).
- [COMPLETED] T060B - Removed obsolete root pointer docs after reference migration verification (2026-02-22).

## Repository Re-Architecture

- [COMPLETED] T050 - Reorganized repo with target top-level structure scaffold (2026-02-22):
  - `data/`
  - `research/strategy_name/`
  - `strategies/strategy_name/`
  - `live/`
  - `config/`
  - `output/`
  - `docs/` (`PROJECT_STATE.md`, `MODEL_STATE.md`, `RESEARCH_LOG.md`, `TODO.md`)
- [COMPLETED] T051 - Established research/production/live boundary layout and workspace guardrails (2026-02-22).
- [COMPLETED] T052 - Migrated state docs into `docs/` via preserved copies to retain root references (2026-02-22).

- [COMPLETED] T053 - Bootstrapped transition config files config/eligible_stocks.json and config/risk_config.json (2026-02-22).
- [COMPLETED] T054 - Added workspace README guardrails for `research/`, `strategies/`, and `live/` (2026-02-22).


- [COMPLETED] T055 - Normalized legacy script naming to consistent lowercase phase-oriented format (2026-02-22).
- [COMPLETED] T056 - Added canonical bootstrap docs (`README.md`, `docs/WORKFLOW_MAP.md`) for new-session context loading (2026-02-22).

- [COMPLETED] T057 - Completed critical architecture review and readiness assessment in docs/ARCHITECTURE_REVIEW.md (2026-02-22).

## Documentation Modernization

- [COMPLETED] T060 - Updated markdown docs for multi-instrument expansion (2026-02-22).
- [COMPLETED] T061 - Documented multi-strategy architecture and boundaries (2026-02-22).
- [COMPLETED] T062 - Documented frozen 2x production strategy and non-modification rule (2026-02-22).
- [COMPLETED] T063 - Added explicit prohibition of parameter tuning without OOS validation (2026-02-22).



- [COMPLETED] T076 - Pruned excluded symbols from data/stocks per user decision (ETERNAL, JIOFIN, KWIL, MAXHEALTH, TMPV) (2026-02-22).
- [COMPLETED] T077 - Added config/data_availability_notes.md for partial-history symbols (HDFCLIFE, INDIGO, SBILIFE) to avoid Phase 4 hard-fail on pre-listing years (2026-02-22).

- [COMPLETED] T078 - Updated config/nifty50_symbols_user.csv to match active data/stocks universe (46 symbols) with zero mismatches (2026-02-22).

- [COMPLETED] T079 - Bootstrapped 2026 index file `data/index/NIFTY 50-01-01-2026-to-31-12-2026.csv` with available YTD daily bars (2026-02-22).
- [COMPLETED] T080 - Bootstrapped 2026 eligible-stock files `data/stocks/SYMBOL/SYMBOL_2026.csv` for all symbols in `config/eligible_stocks.json` (2026-02-22).
- [COMPLETED] T081 - Implemented deterministic upsert for 2026 files (append/update missing dates, dedupe by Date, stable sorting) (2026-02-22).
- [COMPLETED] T082 - Validated 2026 data freshness prior to scan via `output/2026_data_freshness_report.csv` (2026-02-22).
- [COMPLETED] T083 - Updated live position sizing to fixed 1-share execution mode and reflected policy in config/docs/report outputs (2026-02-22).
- [COMPLETED] T084 - Separated stale 2026 backlog from fresh same-day live actionables in scanner logic and output files (2026-02-22).

- [COMPLETED] T085 - Added safe middle-ground duplicate suppression for same-day reruns via emitted_signals state gating keyed by Stock|ImpulseDate (2026-02-22).

- [COMPLETED] T086 - Consolidated live scanner outputs to single actionable file output/live_trade_report.csv (removed backlog file dependency) (2026-02-22).

- [COMPLETED] T087 - Generated per-signal 1-share P&L reports for 2024, 2025, 2026 with resolved/unresolved and realized-total summaries in output/ (2026-02-22).

- [COMPLETED] T088 - Generated per-signal 1-share P&L reports for 2017-2023 with resolved/unresolved and realized-total summaries in output/ (2026-02-22).

- [COMPLETED] T089 - Defined and froze executable next-open model specification (`phase4c_momentum_2x_next_open`) with deterministic entry-band and skip rules (2026-02-22).
- [COMPLETED] T090 - Ran constrained OOS-only entry-band comparison for +/-0.15R, +/-0.25R, +/-0.35R and froze band at 0.15R (`output/phase4c_next_open_oos_band_report.csv`, `config/phase4c_next_open_band_selection.json`) (2026-02-22).
- [COMPLETED] T091 - Recomputed suitability report (IS/OOS) and eligible stocks under frozen next-open model with frozen band 0.15R (`output/stock_suitability_report.csv`, `config/eligible_stocks.json`) (2026-02-22).
- [COMPLETED] T092 - Regenerated annual per-signal P&L reports (2017-2026) under frozen next-open model rules (including deterministic SKIPPED handling and summary rows) in `output/per_signal_pnl_YYYY.csv` (2026-02-22).
- [COMPLETED] T093 - Updated live scanner to next-session execution semantics with frozen next-open 0.15R band metadata and deterministic valid-day single-file output (`output/live_trade_report.csv`) (2026-02-22).

## Orchestration and Canonical Policy

- [COMPLETED] T070 - Extracted frozen Phase 4C production logic into `strategies/phase4c_momentum_2x/` with deterministic module interfaces (2026-02-22).
  - Dependency: Phase 1 complete (satisfied).
  - Blocking for: production-grade validation/live reuse.
- [COMPLETED] T071 - Added `run_research.py` deterministic orchestrator for legacy research pipeline execution (2026-02-22).
  - Dependency: none critical.
- [COMPLETED] T072 - Added `run_validation.py` deterministic orchestrator for Phase 4C IS/OOS and suitability workflows (2026-02-22).
  - Dependency: T070 (recommended) for production-module reuse.
- [COMPLETED] T073 - Added `scripts/run_live_scan.py` deterministic orchestrator wrapper for manual EOD scanning after T079-T082 readiness gates (2026-02-22).
  - Dependency: T024 (`config/eligible_stocks.json`) must exist with qualified symbols.
- [COMPLETED] T074 - Enforced canonical docs source policy (`docs/` as source of truth) and root pointer stubs to reduce drift (2026-02-22).
  - Dependency: none critical.
- [COMPLETED] T075 - Satisfied via root-state pointer conversion plus canonical docs policy baseline (2026-02-22).
  - Dependency: T074.

## Dependency-Ordered Near-Term Sequence

1. T074 - Canonical docs source policy (immediate).
2. T070 - Frozen Phase 4C extraction (immediate).
3. T071 - `run_research.py` orchestrator.
4. T072 - `run_validation.py` orchestrator.
5. T075 - Root/docs anti-drift enforcement.

7. T073 - `run_live_scan.py` orchestrator after 2026 data readiness gates are complete.

## Approved Execution Order

1. Phase 7 - Documentation modernization (execute first).
2. Phase 1 - Repository re-architecture scaffold.
3. Phase 2 - Frozen production model module extraction.
4. Phase 3 - Deterministic NSE daily data pipeline.
5. Phase 4 - Stock suitability evaluation and eligibility export.
6. Phase 5 - Live scanner implementation.
7. Phase 6 - Multi-strategy framework foundation.

## Session Checkpoints

- [COMPLETED] C001 - Captured objectives and constraints from user brief (2026-02-22).
- [COMPLETED] C002 - Audited current repository files and baseline structure (2026-02-22).
- [COMPLETED] C003 - Created initial persistent TODO tracker `TODO.md` (2026-02-22).
- [COMPLETED] C004 - Prepared structured execution plan and paused before scraping (2026-02-22).

- [COMPLETED] C005 - User approved plan with sequencing change: execute documentation update before repository re-architecture (2026-02-22).


- [COMPLETED] C006 - Executed Phase 7 first per user direction; existing markdown files retained as forward references (2026-02-22).


- [COMPLETED] C007 - Phase 7 completed; moved to Phase 1 execution (2026-02-22).


- [COMPLETED] C008 - Executed Phase 1 repository re-architecture scaffold (2026-02-22).


- [COMPLETED] C009 - Completed naming/context critical review before Phase 2 extraction (2026-02-22).




- [COMPLETED] C010 - Repository critically reviewed and naming/bootstrap improvements applied (2026-02-22).


- [COMPLETED] C011 - User confirmed dependency-based TODO update for Phase 2 and orchestration tasks (2026-02-22).


- [COMPLETED] C012 - Executed T074 and T070 in dependency order (2026-02-22).



- [COMPLETED] C013 - Completed T071 (`run_research.py`) implementation and execution verification (2026-02-22).



- [COMPLETED] C014 - Completed T072 (`run_validation.py`) with IS/OOS run and suitability-hook behavior verified (2026-02-22).




- [COMPLETED] C015 - Completed T010A pilot fetch and schema validation (NSE failed in this environment; Yahoo fallback succeeded) (2026-02-22).



- [COMPLETED] C016 - Executed user-approved scale for RELIANCE 2013-2025 with separate yearly files (2026-02-22).



- [COMPLETED] C017 - Completed approved folder refactor and orchestrator path stabilization (2026-02-22).



- [COMPLETED] C018 - Completed root pointer-doc cleanup (T060B) with docs-only canonical state governance (2026-02-22).


- [IN PROGRESS] C019 - Executing full T010 expansion for all non-RELIANCE stocks across 2012-2025 (2026-02-22).



- [COMPLETED] C020 - Audited data/stocks coverage vs config/nifty50_symbols_user.csv for 2012-2025; identified missing files and date gaps (2026-02-22).


- [COMPLETED] C021 - Applied user-directed universe pruning and documented partial-history handling notes (2026-02-22).


- [COMPLETED] C022 - Active universe symbol file synchronized with stock folders; suitability runner precondition cleared (2026-02-22).


- [COMPLETED] C023 - Implemented and executed suitability runner with partial-history symbol-loop guard (2026-02-22).


- [COMPLETED] C024 - Completed suitability-to-live transition path (T079-T082 then T073) (2026-02-22).


- [COMPLETED] C025 - Added explicit 2026 data-readiness sub-tasks (T079-T082) as prerequisites before T073 implementation (2026-02-22).


- [COMPLETED] C026 - Executed T079-T082 then T073 live-scan orchestration in required order (2026-02-22).


- [IN PROGRESS] C027 - Live scan pipeline operational; awaiting next directive (2026-02-22).


- [IN PROGRESS] C028 - Live pipeline complete; ready for operational hardening or next strategy expansion tasks (2026-02-22).


- [COMPLETED] C029 - Applied and verified live-scan policy updates for fixed-share sizing and fresh-only actionables (2026-02-22).


- [IN PROGRESS] C030 - Live policy updates complete; awaiting next operational directive (2026-02-22).


- [COMPLETED] C031 - Verified same-day rerun suppression: fresh report stays empty on repeat runs for same trade date (2026-02-22).


- [COMPLETED] C032 - Verified same-day reruns preserve one-file report with valid current trade-date signals (2026-02-22).


- [COMPLETED] C033 - Built annual per-signal P&L reports (2024-2026) in output folder (2026-02-22).


- [IN PROGRESS] C034 - Annual P&L report generation complete; awaiting next analysis directive (2026-02-22).


- [COMPLETED] C035 - Built annual per-signal P&L reports (2017-2023) requested by user (2026-02-22).


- [COMPLETED] C036 - Completed next-open model governance and deterministic rule freeze precondition via T089/T090 (2026-02-22).

- [COMPLETED] C037 - Completed T091 recomputation under frozen next-open 0.15R band (2026-02-22).

- [COMPLETED] C038 - Completed T092 annual per-signal P&L regeneration (2017-2026) under frozen next-open 0.15R model (2026-02-22).

- [COMPLETED] C039 - Completed T093 live scanner alignment to frozen next-open 0.15R execution rules (2026-02-22).

- [IN PROGRESS] C040 - Next-open migration execution complete through T093; awaiting user direction for post-migration consolidation (2026-02-22).

- [COMPLETED] C041 - Exported yearly next-open P&L summary CSV to `output/yearly_pnl_summary_next_open_2017_2026.csv` (2026-02-22).
