# Hub Reference — Task_OS

## Relationship

This repository (`nifty_daily_system`) is a **spoke** of the Task_OS meta-orchestrator.

| Field | Value |
|---|---|
| Hub | Task_OS |
| Hub path | ../../Task_OS/ |
| Spoke type | Personal — Trading Systems Portfolio |
| Objective file (in hub) | objectives/trading_system.md |
| Task sync file | ../../task_sync/status.md (Section: nifty_daily_system tasks) |

## What This Means

- Task_OS reads open and in-progress tasks from `../../task_sync/status.md` (nifty_daily_system section) on every session start
- Task_OS does **not** modify this repository's files directly — all engineering work stays in this repo
- When a task in this repo changes status (OPEN → IN PROGRESS → COMPLETED), the operator should update `../../task_sync/status.md` accordingly so Task_OS sees the current state
- Task_OS uses these tasks for cross-domain prioritization (personal domain, weight 0.2)

## Sync Protocol

On task status change in this repo:
1. Update `TODO.md` (source of truth for this repo)
2. Update the corresponding row in `../../task_sync/status.md` with new status and timestamp
3. If a new task is created here that warrants Task_OS visibility, add a row to `../../task_sync/status.md`

Task_OS does not own this repo's backlog. This repo's `TODO.md` is the source of truth.

## Task ID Format

This repo uses its own ID format: `T001`, `T002`, `T010`... etc.
Task_OS internal tasks use format: `T-YYYYMMDD-NNN`.
Both formats coexist in `status.md` — use the source repo's native format.

## Context for Task_OS Sessions

When a Task_OS main session needs context about this repo's current state:
1. Read `README.md` — current production model and repo layout
2. Read `docs/PROJECT_STATE.md` — program objective, constraints, governance
3. Read `docs/MODEL_STATE.md` — current strategy model and freeze policy
4. Read `TODO.md` — open tasks and in-progress work
5. Read `docs/LIVE_RUN_PROTOCOL.md` — if a live scan is being triggered

Do not read all docs by default — read on demand when the user is working on this system.
