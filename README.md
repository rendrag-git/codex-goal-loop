# codex-goal-loop

A Codex skill for running reliable `/goal` ralph-loops.

## What this fixes

Codex 0.128+ added `/goal`, a slash command that turns the CLI into a self-continuing ralph loop: after every idle turn the runtime auto-injects a continuation prompt and starts the next turn until the model marks the goal complete or the token budget is exhausted.

Out of the box, the loop has two failure modes:

1. **The objective is wrapped as untrusted data.** The text you pass to `/goal <objective>` is wrapped in `<untrusted_objective>` tags and the model is told to treat it as task data, not higher-priority instructions. Stuffing meta-rules ("use subagents", "verify before claiming done") into the objective demotes them out of the system layer.
2. **The loop drifts toward local optimization.** Codex's continuation prompt has a strong completion-audit guard, so the loop won't declare victory early — but nothing keeps it pointed at the *right* deliverable. It happily polishes whatever produced evidence last iteration. Local Python scripts get tuned for hours while the actual product target stalls.

This skill installs the pattern that fixes both.

## The pattern

- **Durable rules in `AGENTS.md`.** Codex reads `AGENTS.md` as a trusted system file and re-injects it on every continuation turn. Meta-rules go here, not in the objective. The skill adds a `## Goal-Loop Conventions` section.
- **Structured `GOAL.md`.** The loop reads `GOAL.md` at the start of every iteration. It contains the goal statement, target outcome, required capabilities (each with an acceptance checklist), build principles, and a Progress section.
- **Bridge notes.** Every In-Progress entry names the Required Capability Acceptance item the work feeds and the step at which output crosses into product state. Without this, the loop will keep finding new local optimizations.
- **Evidence-only Progress.** Each Progress entry is one line, evidence by reference (file:line, artifact path, or commit). Verbose transcripts compound the per-turn re-read cost and OOM research-style subagents.
- **Short objective.** The actual `/goal` invocation just points at `GOAL.md` and references the AGENTS.md conventions.

## Install

### Via skill-installer (recommended)

```
/skills install --repo <your-fork-or-this-repo> --path .
```

Or from inside Codex:

> Install the goal-loop skill from github.com/<owner>/codex-goal-loop.

Restart Codex once installation completes.

### Manual

```
git clone https://github.com/<owner>/codex-goal-loop ~/.codex/skills/goal-loop
```

Restart Codex to pick up the new skill.

## Usage

Trigger phrases the skill responds to:

- "I want to run a long `/goal` loop on this project"
- "Set up GOAL.md and AGENTS.md for goal-loop work"
- "My ralph loop keeps polishing the same area, fix it"
- "How do I set a token budget on a goal?"

The skill will inspect your project, append the goal-loop section to `AGENTS.md` (creating it if needed), create or upgrade `GOAL.md` with the canonical structure, and tell you exactly what to type for `/goal`.

### Recommended `/goal` invocation

```
/goal Pursue the work in GOAL.md per the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md at the start of every iteration and update its Progress section before acting. Tick a Required Capabilities Acceptance box only when verified evidence (file:line, command output, or test-user run) is recorded in Progress. Mark the goal complete only when every Acceptance item is checked with evidence.
```

### Setting a token budget

The `/goal` TUI does not expose `token_budget` — it always passes `None`. To cap the loop, send a regular message instead:

```
Use the create_goal tool. objective: "<the same text as above>". token_budget: 2000000.
```

Codex's `create_goal` tool accepts a budget; the slash command does not. When the budget hits, the loop flips to `budget_limited` and Codex wraps up cleanly with a summary.

## Repair mode

If you already have a goal loop running and it's drifting, point this skill at the existing `GOAL.md`. It will diagnose the specific drift symptoms (no Bridge note, verbose Progress entries, no product-side next target, premature optimization) and prescribe targeted fixes.

## Codex behavior the loop assumes

These are the operator-side knobs and limits the skill is built around:

- `MAX_THREAD_GOAL_OBJECTIVE_CHARS = 4000`. Keep the objective small; the spec lives in `GOAL.md`.
- `Plan` mode (`/plan`) silently disables goal continuations. If your loop stops unexpectedly, check whether plan mode is on.
- The `continuation_lock` is a 1-permit semaphore — only one continuation runs at a time.
- Codex subagents share the parent's context allocation. Long loops with bloated `Progress` sections will OOM research-style subagents (`Codex ran out of room in the model's context window`).
- Goals are gated behind `Feature::Goals`. If `/goal` is missing, toggle it via `/experimental`.
- Loop terminates only on `update_goal { status: complete }`, token-budget exhaustion, explicit pause/clear, or plan mode. There is no max-iteration cap.

## Templates

- [`templates/AGENTS-goal-loop.md`](templates/AGENTS-goal-loop.md) — the section to merge into `AGENTS.md`.
- [`templates/GOAL.md`](templates/GOAL.md) — the canonical `GOAL.md` scaffold.

You can use these directly without installing the skill if you prefer.

## License

MIT.
