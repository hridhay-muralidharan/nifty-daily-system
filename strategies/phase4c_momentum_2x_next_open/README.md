# Phase 4C Next-Open Variant (2x Target)

This folder contains the executable model variant where entry is evaluated at
the next trading-session open after impulse detection.

Frozen mechanics:
- Signal detection remains unchanged from Phase 4C impulse logic.
- Stop = impulse low.
- Target = impulse high + 2 x impulse range.
- Entry only if next-open passes deterministic band and gap guards.

This is the frozen production contract. Experimental changes belong under
`research/<strategy_name>/` first. Do not tune this module in place; promote a
validated experiment into a new strategy folder or an explicitly reviewed
replacement, then update validation outputs and the live scanner together.

This variant exists to align backtest assumptions with EOD-detected live execution.
