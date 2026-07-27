# Public Release Checklist

Use this before uploading the repository to GitHub.

## Must Do

- Confirm raw OHLC CSV files under `data/` are not committed unless you have redistribution rights.
- Confirm `__pycache__/`, local virtual environments, and generated runtime reports are ignored.
- Choose a repository license. MIT is usually appropriate if you want others to clone, modify, and reuse the code, but confirm your preference before publishing.
- Add a short GitHub repository description, for example:
  `Deterministic NIFTY 50 daily trading scanner with research, validation, and manual live-run workflow.`
- Add topics such as:
  `trading-system`, `nifty50`, `python`, `backtesting`, `product-management`, `quant-research`, `daily-ohlc`.

## Recommended GitHub Flow

```bash
git init
git add .
git status
git commit -m "Prepare public release"
git branch -M main
git remote add origin git@github.com:<your-user>/<repo-name>.git
git push -u origin main
```

## Suggested Review Before Applying

- Pin the three strongest proof links in your resume or portfolio:
  - `README.md`
  - `docs/PORTFOLIO_BRIEF.md`
  - `docs/WORKFLOW_MAP.md`
- In applications, describe the project as a productized trading research workflow, not just a backtest.
- Be ready to explain why next-open execution is more realistic than impulse-close execution for an EOD scanner.
- Be ready to explain the failure modes: data quality, overfitting, slippage, corporate actions, and user risk behavior.
