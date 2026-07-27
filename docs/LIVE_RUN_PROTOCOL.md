# Live Run Protocol

Last updated: 2026-02-23

Purpose: deterministic manual end-of-day live scan for the frozen `phase4c_momentum_2x_next_open` model.

## Preconditions
1. Run after EOD data is expected to be available.
2. Ensure required configs exist:
- `config/eligible_stocks.json`
- `config/risk_config.json`
- `config/phase4c_next_open_band_selection.json`
3. Confirm risk mode in `config/risk_config.json`:
- `position_sizing_mode` must be `fixed_shares`
- `shares_per_signal` must be `>= 1` (current policy is `1`)

## Execute
Run exactly:

```bash
python3 scripts/run_live_scan.py
```

This orchestrator runs:
1. `live/update_2026_data.py`
2. `live/live_scan.py`

## Validate Outputs
1. Data freshness gate:
- Check `output/2026_data_freshness_report.csv`
- Status should be `OK`; if not, treat as blocked/needs review before acting

2. Live trade report:
- Check `output/live_trade_report.csv`
- Confirm required semantics:
- `Entry status` = `PENDING_NEXT_OPEN_BAND_CHECK`
- `Model variant` = `phase4c_momentum_2x_next_open`
- Entry-band fields populated: `Entry band R`, `Entry lower band`, `Entry upper band`

3. State/idempotency:
- Check `live/live_signal_state.json`
- Confirm fields update: `scan_trade_date`, `report_signals_count`, `newly_emitted_count`, `emitted_signals`

## Execution Interpretation
- Signals in `output/live_trade_report.csv` are next-session candidates.
- `Entry` remains blank at EOD.
- Actual entry decision is made at next open using the frozen entry-band rule.

## Fast Start In New Chat
If user sends `/live-run`, perform this sequence:
1. Open `docs/LIVE_RUN_PROTOCOL.md`.
2. Run `python3 scripts/run_live_scan.py` (or `python` on Windows).
3. Report:
- freshness issue count from `output/2026_data_freshness_report.csv`
- signal row count from `output/live_trade_report.csv`
- symbols emitted for current `scan_trade_date`
