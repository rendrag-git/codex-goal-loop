# Goal State Machine Options

Use this reference when deciding how a goal loop should track state.

## Markdown Only

Use when the project is small, the user wants minimal tooling, or no machine-readable workflow is needed.

Files:

- `AGENTS.md`: durable loop rules.
- `GOAL.md`: goal, target outcome, required capabilities, acceptance items, source-of-truth files, progress, blockers, and iteration log.

Pros: simple, reviewable, easy to edit.

Risk: long loops can turn `Progress` into a transcript unless the skill enforces terse entries.

## GOAL.md Plus SQLite

Use when the user wants a local state machine without Linear.

Files:

- `GOAL.md`: canonical human-readable state.
- `.goal-loop/state.sqlite`: local machine-readable ledger.
- `.gitignore`: should ignore `.goal-loop/` in the target project.

SQLite tracks local IDs, acceptance status, evidence, blockers, progress events, and mismatches. If SQLite and `GOAL.md` disagree, report the mismatch and treat `GOAL.md` as canonical.

Use:

```bash
python3 scripts/goal_loop.py init-db --db .goal-loop/state.sqlite
python3 scripts/goal_loop.py import-md --goal GOAL.md --db .goal-loop/state.sqlite
python3 scripts/goal_loop.py audit --goal GOAL.md --db .goal-loop/state.sqlite
```

## Linear Backed

Use when Linear is available and the project benefits from external issue IDs, dependencies, comments, and status sync.

Linear should not be the only source of truth. Keep repo evidence paths and acceptance state in `GOAL.md`. Map local IDs to Linear IDs when useful.

Good pattern:

- `GOAL.md` owns acceptance and evidence.
- Linear owns work queue, assignment, and external status.
- Updates link to files, commands, artifacts, or run IDs.
