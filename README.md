# codex-goal-loop

A pattern for running Codex `/goal` ralph-loops that don't drift.

## Background

Codex 0.128 added `/goal`, which turns the CLI into a self-continuing ralph loop. After every idle turn, the runtime auto-injects a continuation prompt and starts the next turn. The loop terminates when the model calls `update_goal { status: complete }`, when the token budget is exhausted, when you pause or clear the goal, or when you switch to plan mode (which silently disables continuations).

The continuation prompt has a strong completion-audit guard, so the loop will not declare victory early. That part is fine. The two things that actually go wrong:

1. The objective string you pass to `/goal` gets wrapped in `<untrusted_objective>` tags. The runtime tells the model to treat it as task data, not as higher-priority instructions. Rules you put in the objective can still steer the model, but they sit in a weaker spot than rules in `AGENTS.md`, which is in the system layer and gets re-injected every continuation turn. Durable rules belong in `AGENTS.md`.

2. Nothing keeps the loop pointed at the right deliverable. Whatever produced evidence last iteration is what gets refined next. You can spend hours polishing a local Python script while the actual product work sits.

This repo is a documented pattern for fixing both. It contains two templates you copy into your own project, plus a small Codex skill if you want help writing the goal, setting up the loop, adding optional local state, or repairing drift.

## The pattern

Three things go into your project repo:

**1. A goal-loop section appended to `AGENTS.md`.** Codex reads this file as part of the trusted system context. Durable rules for the loop live here. See [`templates/AGENTS-goal-loop.md`](templates/AGENTS-goal-loop.md).

**2. A structured `GOAL.md` at the repo root.** The loop reads it at the start of every continuation turn. It contains the goal statement, target outcome, required capabilities (each with an acceptance checklist), build principles, and a Progress section. See [`templates/GOAL.md`](templates/GOAL.md).

**3. A short `/goal` invocation that points at `GOAL.md` instead of stuffing the spec into the objective.** The skill should help write `GOAL.md` first, then produce a short command that does not conflict with the repo docs. Recommended:

```
/goal Pursue the current goal in GOAL.md under the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md before each iteration, keep its state concise, verify before checking acceptance items, and call update_goal complete only when every acceptance item is proven with evidence.
```

The pieces that make the pattern work:

- **Bridge notes.** Every In-Progress entry in `GOAL.md` names the Required Capability Acceptance item the current work feeds, and the step at which the output crosses into product state. Without this, the loop will keep finding new local refinements because there is no recorded link between what it is doing and what is supposed to be true at the end.

- **Acceptance checklists, not paragraphs.** Each capability has a list of concrete deliverables a fresh reader could verify. The completion-audit prompt in the continuation template wants to map every requirement to evidence. Paragraphs are harder to tick off than `- [ ]` items.

- **Evidence-only Progress entries.** One line each, evidence by reference (file:line, artifact path, or commit). Verbose transcripts compound the per-turn re-read cost and will OOM research-style subagents because Codex subagents share parent context allocation. If the parent thread has a bloated `Progress` section, a research subagent will return `Codex ran out of room in the model's context window`.

- **Pivot triggers.** After completing a local sub-task, the next iteration's recorded next action must either advance a different Acceptance item or write the explicit blocker preventing that pivot. No stacking further refinements on the same local branch without recording why.

- **Optional local state.** Users without Linear can use `.goal-loop/state.sqlite` as a machine-readable local ledger for IDs, statuses, blockers, and evidence. `GOAL.md` remains canonical if the DB disagrees. Keep `.goal-loop/` gitignored in the target project.

## Writing the goal

The skill's first job is often to help write the goal before `/goal` is set.

The right flow:

1. Inspect `README.md`, `AGENTS.md`, existing `GOAL.md`, `PROJECT.md`, `STATUS.md`, and obvious plan docs.
2. Draft or refine `GOAL.md` around the actual end state, non-goals, source-of-truth files, acceptance criteria, blockers, and verification commands.
3. Check that the short `/goal` command does not add requirements that conflict with those docs.
4. Give the user the command only after the goal file is coherent enough to run.

## Setting a token budget

The `/goal` TUI does not surface `token_budget`. It always passes `None` to the underlying call. To cap the loop, send a regular message instead of using the slash command:

```
Use the create_goal tool. objective: "<the same text as above>". token_budget: 2000000.
```

The `create_goal` tool accepts a budget. It fails if the thread already has an active goal, so use a fresh thread or clear/pause/reset the existing goal first. When the budget is reached, status flips to `budget_limited`, a different template is injected, and Codex wraps up the turn cleanly with a summary.

## Optional SQLite state

This repo includes a small helper for users who want a local machine-readable state ledger without Linear:

```
python3 scripts/goal_loop.py init-db --db .goal-loop/state.sqlite
python3 scripts/goal_loop.py import-md --goal GOAL.md --db .goal-loop/state.sqlite
python3 scripts/goal_loop.py audit --goal GOAL.md --db .goal-loop/state.sqlite
```

The DB is optional. It mirrors IDs and statuses from `GOAL.md`, reports mismatches, and never rewrites the goal file.

## Other Codex behavior worth knowing

- The objective is capped at 4000 characters (`MAX_THREAD_GOAL_OBJECTIVE_CHARS`). Keep it short. The full spec lives in `GOAL.md`.
- Plan mode silently disables goal continuations. If your loop stops unexpectedly, check whether plan mode is on.
- The continuation lock is a single-permit semaphore. Only one continuation runs at a time.
- Goals are gated behind `Feature::Goals`. If `/goal` is missing from the slash menu, toggle it via `/experimental`.
- There is no max-iteration cap. The loop runs until completion, budget exhaustion, pause, or plan-mode entry.

## Repair mode

If you have a goal loop that is already drifting, the same templates apply, but the specific things to fix in your existing `GOAL.md` are usually:

- No Bridge note in In-Progress. Add one that names the Acceptance item the current work feeds and the step at which output crosses into product state.
- Verbose Progress entries with full command transcripts. Compress past entries to one-line evidence-pointer format.
- The recorded next action is always another local refinement. Replace it with the first product-side Acceptance item to attempt, or write the blocker that prevents the pivot.
- Concurrency, caching, or alternate code paths added before a baseline run was ever observed to be slow. Note this in Progress and roll the unnecessary path back if it complicates verification.

## Optional skill

There is a `SKILL.md` in this repo. If you install it as a Codex skill, Codex will help write the goal, append the section to `AGENTS.md`, scaffold or upgrade `GOAL.md`, tell you what to type for `/goal`, optionally initialize local SQLite state, and diagnose drift.

The skill is a convenience. Copying the templates by hand does the same first-time setup. Where the skill earns its slot is the repair pass on a loop that has already been running.

Install via `skill-installer`:

```
/skills install --repo rendrag-git/codex-goal-loop --path .
```

Or from inside Codex:

> Install the goal-loop skill from github.com/rendrag-git/codex-goal-loop.

Restart Codex once installation completes.

## Templates

- [`templates/AGENTS-goal-loop.md`](templates/AGENTS-goal-loop.md)
- [`templates/GOAL.md`](templates/GOAL.md)
- [`templates/goal-state.schema.sql`](templates/goal-state.schema.sql)

You can use these directly without installing the skill.

## License

MIT.
