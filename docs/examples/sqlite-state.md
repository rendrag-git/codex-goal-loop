# SQLite-Backed Local State

Use this when you want a machine-readable local state ledger but do not use Linear.

`GOAL.md` stays canonical. SQLite mirrors IDs, statuses, blockers, evidence, and mismatch checks.

## Setup

From the target repo:

```bash
mkdir -p .goal-loop
python3 /path/to/codex-goal-loop/scripts/goal_loop.py init-db --db .goal-loop/state.sqlite
python3 /path/to/codex-goal-loop/scripts/goal_loop.py import-md --goal GOAL.md --db .goal-loop/state.sqlite
```

Add this to `.gitignore`:

```gitignore
.goal-loop/
```

## Audit

```bash
python3 /path/to/codex-goal-loop/scripts/goal_loop.py audit --goal GOAL.md --db .goal-loop/state.sqlite
```

Example mismatch:

```json
{
  "severity": "warning",
  "code": "status_mismatch",
  "message": "CAP-1.1 is open in GOAL.md but blocked in SQLite. GOAL.md is canonical."
}
```

## When To Use It

Use SQLite when:

- you want local queryable state
- you do not have Linear
- you want a compact audit surface for long loops

Do not use SQLite to hide state from `GOAL.md`. A fresh Codex session should still understand the goal by reading the repo files.
