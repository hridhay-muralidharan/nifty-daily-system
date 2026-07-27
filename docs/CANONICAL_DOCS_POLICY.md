# Canonical Docs Policy

Last updated: 2026-02-22

## Source of Truth
- Canonical state/governance docs live under `docs/`.
- Root-level state markdown files for state/governance are intentionally absent.

## Canonical Files
- `docs/PROJECT_STATE.md`
- `docs/MODEL_STATE.md`
- `docs/RESEARCH_LOG.md`
- `docs/SYSTEM_OVERVIEW.md`
- `docs/WORKFLOW_MAP.md`
- `docs/ARCHITECTURE_REVIEW.md`

## TODO Exception
- `TODO.md` at repository root remains operationally primary for active task updates.
- `docs/TODO.md` is a deterministic mirror of `TODO.md`.

## Update Rule
When updating any canonical doc:
1. Edit the corresponding file under `docs/`.
2. Do not create duplicate root-level state/governance markdown copies.
3. For TODO changes, edit `TODO.md` then mirror to `docs/TODO.md`.

## Drift Prevention Baseline
- Root state/governance docs are removed, eliminating root/docs drift for those files.
- Remaining sync risk is limited to TODO mirroring only.
- A deterministic sync helper may be added in a later task (T075).
