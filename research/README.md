# Research Workspace

Purpose: hold experimental and validation scripts only.

Rules:
- No direct use by live scanner.
- No production parameter mutation without OOS validation.
- Strategy experiments remain isolated under strategy-specific subfolders.

Recommended experiment contract:
- Add a `README.md` describing the hypothesis, exact rules, data period, and metrics.
- Keep experiment code and validation code in the same strategy-specific folder.
- Write results to clearly named files under `output/` and record the run configuration.
- Compare against the frozen production baseline before proposing promotion.
