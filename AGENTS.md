# AGENTS Instructions

## Purpose
Repository-specific operating rules for coding agents working in `nifty_daily_system`.

## Startup Priority
1. Read `README.md`.
2. Read `docs/WORKFLOW_MAP.md`.
3. For live operations, read `docs/LIVE_RUN_PROTOCOL.md`.

## Command Shortcuts
- `/live-run`: execute the live-run workflow from `docs/LIVE_RUN_PROTOCOL.md` without asking the user to restate steps.

## /live-run Required Behavior
When user message is exactly `/live-run` or starts with `/live-run`:
1. Run `python scripts/run_live_scan.py`.
2. Validate `output/2026_data_freshness_report.csv` and `output/live_trade_report.csv`.
3. Return a compact execution summary including:
- freshness issues count
- current scan trade date
- live report row count
- symbols in the report
4. If any non-OK freshness statuses exist, explicitly flag them as a run risk.
