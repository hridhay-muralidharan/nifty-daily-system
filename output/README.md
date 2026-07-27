# Output Artifacts

`output/` is mostly generated and ignored by Git.

The public release keeps only selected proof artifacts:

- `phase4c_next_open_oos_band_report.csv`
- `stock_suitability_report.csv`
- `yearly_pnl_summary_next_open_2017_2026.csv`

Operational reports such as `live_trade_report.csv`, freshness reports, and download failure logs are regenerated locally.

The kept CSVs are research evidence, not a live performance record. In particular, `yearly_pnl_summary_next_open_2017_2026.csv` is model accounting under the repository's fixed-share configuration; no real-money trades are represented. Read the methodology and disclosure in the root `README.md` before interpreting these figures.
