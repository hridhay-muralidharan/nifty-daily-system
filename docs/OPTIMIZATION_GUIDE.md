# Optimization Guide

Treat this repository as a controlled research framework, not as a parameter leaderboard. A change is useful only if it survives realistic validation and remains understandable to the person operating it.

## Research Loop

For every hypothesis:

1. Write the hypothesis and expected mechanism in `docs/RESEARCH_LOG.md` or a dated research note.
2. Create an isolated experiment under `research/<strategy_name>/`.
3. Keep the current production module and frozen configs unchanged.
4. Run the experiment on a defined in-sample period.
5. Evaluate the same candidate on untouched out-of-sample data.
6. Compare against the frozen baseline and meaningful simple benchmarks.
7. Record trade count, win rate, expectancy, profit factor, total R, yearly results, skipped signals, unresolved trades, and drawdown or losing streak behavior where available.
8. Promote only after the acceptance criteria are written down and the live scanner is aligned with the tested rules.

The existing next-open band test is an example: it compares `0.15R`, `0.25R`, and `0.35R` using the OOS-only 2020-2025 selection scope, then freezes the selected value in `config/phase4c_next_open_band_selection.json`.

## Safe Experiment Order

Change one class of decision at a time, in this order:

1. Execution assumptions: next-open handling, gap rules, and same-day OHLC ordering.
2. Entry definition: impulse and break-of-structure conditions.
3. Risk and exit definition: stop placement, target multiple, or trailing logic.
4. Universe and suitability: symbols, history requirements, and exclusions.
5. Portfolio behavior: position sizing, overlap, exposure, and capital limits.
6. Costs and implementation effects: fees, slippage, liquidity, and corporate actions.

Do not tune several layers together. That makes it difficult to know what caused an apparent improvement and increases the risk of overfitting.

## Useful Commands

Inspect available pipeline steps:

```bash
python3 scripts/run_research.py --help
python3 scripts/run_validation.py --help
```

Run only the legacy model chain while iterating on signal logic:

```bash
python3 scripts/run_research.py --from-step phase1_bos --to-step phase4c_momentum_2x
```

Run the complete validation workflow:

```bash
python3 scripts/run_validation.py
```

Use `--strict-optional` when you want missing optional validation scripts to fail the run instead of being skipped.

## What Not To Do

- Do not select parameters on the full history and call the result OOS.
- Do not use the same data period repeatedly for selection without acknowledging the multiple-testing risk.
- Do not compare a modified strategy with a baseline using different symbols, dates, data cleaning, or trade accounting.
- Do not overwrite the frozen production configuration just to test an idea.
- Do not promote a backtest directly to live use without updating the production module, validation artifacts, live scanner, and documentation together.
- Do not infer fills at the signal candle close when the intended workflow enters at the next session open.

## Promotion Checklist

A candidate is ready for serious review only when:

- The rules are deterministic and executable from OHLC data.
- The experiment is isolated from production code.
- The test period, universe, and data source are recorded.
- OOS results are positive or otherwise meet the pre-declared criteria without relying on one exceptional year.
- Costs, slippage, gaps, unresolved trades, and same-bar stop/target ordering are addressed.
- The candidate is compared with the frozen baseline and rejected variants.
- The live scanner emits the same signal, entry, stop, target, skip, and state semantics.
- The chosen parameters and rationale are frozen in config and documented.

## Suggested Extension Structure

```text
research/my_variant/
  README.md                 # hypothesis, rules, periods, findings
  experiment.py             # research implementation
  validation.py             # IS/OOS evaluation
strategies/my_variant/
  README.md                 # frozen production contract
  frozen_model.py           # promoted deterministic logic
```

Keep the baseline reports and rejected variants. They are valuable evidence of product judgment, research discipline, and learning, not clutter.
