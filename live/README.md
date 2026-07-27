# Live Workspace

Purpose: hold manually triggered end-of-day scanners and reporting scripts.

Rules:
- Manual trigger only.
- No auto-execution.
- Must consume production strategy modules only.

Current live output semantics (Phase 4C next-open variant):
- Scanner emits candidates for the latest available trade date impulse events.
- Entry is pending next-session open and therefore reported as blank until open-time validation.
- Report includes frozen entry-band metadata for deterministic next-open execution checks.
