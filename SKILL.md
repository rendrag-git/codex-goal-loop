---
name: goal-loop
description: Use when the user asks how to use Codex `/goal`, needs help writing a goal before setting it, wants a short non-conflicting `/goal` command, wants GOAL.md and AGENTS.md set up for long-running goal-loop work, needs a token budget, wants a local state machine without Linear, or reports a stopped or drifting goal loop.
metadata:
  short-description: Make Codex /goal loops stay on a real product target
---

# Goal-Loop

Codex `/goal` turns a thread into a self-continuing loop. The loop works best when the slash-command objective is short and the durable state lives in repo files.

Core rule: `GOAL.md` is the human source of truth. The `/goal` command is only the launcher. Optional SQLite can mirror local state, but it does not replace `GOAL.md`.

## Modes

Pick the mode that matches the user request.

### 1. Help Write The Goal

Use this when the user wants to write or refine the goal before setting `/goal`.

1. Inspect the repo first. Read likely source files: `README.md`, `AGENTS.md`, existing `GOAL.md`, `PROJECT.md`, `STATUS.md`, and obvious plan docs.
2. Identify the intended end state, non-goals, canonical docs, required capabilities, acceptance checks, blockers, and verification commands.
3. Ask only for product intent that cannot be inferred from files.
4. Draft or revise `GOAL.md` as a state tracker, not an action log.
5. Run a conflict check before presenting the `/goal` command: do not introduce requirements, rules, or completion criteria that contradict repo docs.

Use `templates/GOAL.md` as the shape. Prefer stable local IDs such as `CAP-1`, `CAP-1.1`, or project-specific IDs already present in the repo.

### 2. Generate The Short `/goal`

The `/goal` text should point at `GOAL.md` and `AGENTS.md`; it should not restate the whole spec.

Recommended command:

```text
/goal Pursue the current goal in GOAL.md under the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md before each iteration, keep its state concise, verify before checking acceptance items, and call update_goal complete only when every acceptance item is proven with evidence.
```

If the repo has no `AGENTS.md`, create one or append `templates/AGENTS-goal-loop.md` before giving the command.

### 3. Set Up A New Loop

1. Inspect current files.
2. Append `templates/AGENTS-goal-loop.md` to `AGENTS.md`. If a `## Goal-Loop Conventions` section already exists, ask before replacing it.
3. Create or upgrade `GOAL.md`. Fill what can be inferred. Leave precise `<!-- NEEDS-USER: ... -->` markers only for unknown user intent.
4. Tell the user the short `/goal` command.
5. If the user wants machine-readable local state, offer optional SQLite:

```bash
python3 scripts/goal_loop.py init-db --db .goal-loop/state.sqlite
python3 scripts/goal_loop.py import-md --goal GOAL.md --db .goal-loop/state.sqlite
```

Tell them to gitignore `.goal-loop/` in the target project. SQLite is a local ledger for IDs, statuses, evidence, blockers, and mismatch audits; `GOAL.md` remains canonical.

### 4. Budget A Loop

The `/goal` TUI does not surface `token_budget`. Use a regular chat instruction instead:

```text
Use the create_goal tool. objective: "Pursue the current goal in GOAL.md under the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md before each iteration, keep its state concise, verify before checking acceptance items, and call update_goal complete only when every acceptance item is proven with evidence." token_budget: 2000000.
```

Warn that `create_goal` fails if the current thread already has an active goal. Use a fresh thread or clear/pause/reset the existing goal first.

### 5. Resume Or Supervise A Loop

1. Call `get_goal` if available.
2. Read `GOAL.md` and `AGENTS.md`; do not rely on memory.
3. Compare current work to the active acceptance item and Bridge note.
4. Run only safe status probes while waiting at human or live-system gates.
5. If supervising a tmux or external Codex loop, report current goal state, latest evidence, blocker, and next action. Do not turn supervision into a transcript.

### 6. Repair Drift

Read `GOAL.md` before changing anything. Look for:

- No Bridge note in `In Progress`.
- Progress entries that are transcript-like instead of state pointers.
- Checked acceptance items without evidence.
- A next action that keeps refining the same local artifact without a product-side pivot.
- Local proof marked as live proof.
- Premature concurrency, caching, or alternate paths before a baseline showed the need.

Use the audit helper when this repo's scripts are available:

```bash
python3 scripts/goal_loop.py audit --goal GOAL.md
python3 scripts/goal_loop.py audit --goal GOAL.md --db .goal-loop/state.sqlite
```

When the same fix has failed twice, stop and write the blocker into `GOAL.md` rather than trying a third variant.

### 7. Troubleshoot `/goal`

Use `references/codex-goal-internals.md` for source-backed behavior and version caveats. Check these first:

- `/goal` missing: goals may be behind `Feature::Goals`; check `/experimental`.
- Loop stopped: plan mode may suppress continuations, or the goal may be paused, complete, or budget-limited.
- Budget not applied: the slash command does not expose `token_budget`; use `create_goal`.
- New goal failed: an active goal already exists in the thread.
- Loop drifted: `GOAL.md` is too vague, too verbose, or not tied to acceptance evidence.

For state-machine design choices, read `references/state-machine-options.md`.

## What This Skill Is Not

- Not a replacement for `/goal`.
- Not a generic project initializer; use `/init` for normal Codex setup.
- Not a way to bypass completion audit.
- Not a Linear dependency. Linear is optional; repo-local IDs and evidence are the portable core.
