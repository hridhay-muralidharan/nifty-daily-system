# Stock Data Availability Notes

Last updated: 2026-02-22

## Active Analysis Universe
The following symbols were intentionally removed from `data/stocks` and are excluded from analysis runs:
- ETERNAL
- JIOFIN
- KWIL
- MAXHEALTH
- TMPV

## Partial-History Symbols (Expected)
For these symbols, earlier years are unavailable due to listing-history constraints. This is expected and should not block Phase 4 processing.

- HDFCLIFE: data starts after 2016
- INDIGO: data starts after 2014
- SBILIFE: data starts after 2016

## Execution Guidance
When running suitability/Phase 4 stock loops:
- Iterate over available yearly files per symbol.
- Do not hard-fail on pre-listing missing years for the partial-history symbols above.
- Treat missing pre-listing years as expected gaps, not data pipeline failures.
