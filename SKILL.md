---
name: goal-loop
description: Set up or repair a Codex `/goal` ralph-loop in the current project. Use when the user wants to run a long-running goal loop, set up GOAL.md and AGENTS.md for goal-loop work, asks how to make `/goal` more reliable or less drifty, says the loop keeps polishing the same thing instead of pivoting, or asks how to set a token budget on a goal.
metadata:
  short-description: Make Codex /goal loops stay on a real product target
---

# Goal-Loop

Codex's `/goal` slash command turns the CLI into a self-continuing ralph loop. After every idle turn the runtime auto-injects a continuation prompt and starts the next turn until the model calls `update_goal { status: complete }` or the token budget is exhausted.

The default loop has two recurring failure modes:

1. The objective text you pass to `/goal` is wrapped in `<untrusted_objective>` tags and the runtime tells the model to treat it as task data, not as higher-priority instructions. Rules you put in the objective can still steer the model but they sit in a weaker spot than rules in `AGENTS.md`, which is in the system layer and gets re-injected on every continuation. Durable rules belong in `AGENTS.md`.

2. The completion-audit guard in the continuation prompt is strong, so the loop will not declare victory early. But nothing keeps it pointed at the right deliverable. Whatever produced evidence last iteration is what gets refined next. Local Python scripts get polished while the actual product target stalls.

This skill installs the pattern that fixes both. Durable rules go in `AGENTS.md`. A structured `GOAL.md` (acceptance checklists, evidence-only Progress section, bridge notes that map work to product capabilities) sits at the repo root. The `/goal` invocation itself stays short.

## When to use

Trigger this skill when:

- The user wants to start a `/goal` run that will iterate for tens of minutes or hours.
- The user reports their goal loop is drifting (polishing the same area, not pivoting).
- The user asks how to set a `token_budget` on a goal (the `/goal` TUI does not expose it).
- The user wants `AGENTS.md` and `GOAL.md` set up for goal-loop work in a new project.
- The user mentions ralph loops or long-running autonomous Codex work.

## What to do

1. Inspect the project. Read any existing `AGENTS.md` at the repo root. Read any existing `GOAL.md`. Note the working directory and what the project is actually about. The templates need a small amount of project-specific content to be useful.

2. Append the goal-loop section to `AGENTS.md`. Use `templates/AGENTS-goal-loop.md` as the source. If `AGENTS.md` does not exist, create it and put this section in. If it exists but already has a `## Goal-Loop Conventions` section, ask the user before overwriting.

3. Create or upgrade `GOAL.md`. Use `templates/GOAL.md` as the scaffold. The template has placeholders for the goal statement, target outcome, required capabilities (with acceptance checklists), build principles, and a Progress section. Fill in what you can infer from the project. Mark the rest with `<!-- TODO: ... -->` so the user can complete it.

4. Tell the user how to invoke `/goal`. The objective should be short and point at `GOAL.md`. Recommended:

   ```
   /goal Pursue the work in GOAL.md per the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md at the start of every iteration and update its Progress section before acting. Tick a Required Capabilities Acceptance box only when verified evidence (file:line, command output, or test-user run) is recorded in Progress. Mark the goal complete only when every Acceptance item is checked with evidence.
   ```

   To set a token budget (the `/goal` TUI does not surface this), they should send a regular message instead:

   ```
   Use the create_goal tool. objective: "<the same text as above>". token_budget: 2000000.
   ```

5. Surface the operator-side knobs the user should know about.

   - `MAX_THREAD_GOAL_OBJECTIVE_CHARS = 4000`. Keep the objective small. The spec lives in `GOAL.md`.
   - Plan mode (`/plan`) silently disables goal continuations. If the loop stops unexpectedly, check whether plan mode is active.
   - The `continuation_lock` is a 1-permit semaphore. Only one continuation runs at a time.
   - Codex subagents share the parent's context allocation. Long goal loops with bloated `Progress` sections will OOM research-style subagents (`Codex ran out of room in the model's context window`). Either keep `Progress` entries terse (evidence-pointer style, not full command transcripts) or run the subagent in a fresh thread.
   - Goals are gated behind `Feature::Goals`. If `/goal` is missing, toggle it via `/experimental`.

## Repair mode

If the user is showing you a loop that is drifting, do not just append more rules. Read their current `GOAL.md` Progress section and look for these specific symptoms:

- No Bridge note. Progress entries record what was built but never map it to a Required Capability Acceptance line. Add a Bridge note under In Progress: "this work feeds Required Capability N Acceptance item `<text>`; output crosses into <product> state at <step>". Without this, every iteration finds another local optimization.
- Verbose Progress entries. Each entry is several hundred characters with full command lines and counter dumps. AGENTS.md tells the loop to re-read GOAL.md every turn, so this compounds. Compress past entries to evidence-pointer format: `- <date>, <one-line summary>. evidence: <artifact path> (<key counters>).`
- No product-side next target. The recorded "next" is always another local refinement. Add an explicit next target tied to an Acceptance item, and a blocker if one is preventing the pivot (for example, "blocker: no authenticated test tenant").
- Premature optimization. The loop added concurrency, caching, or alternate code paths before a slow run was ever observed. Note this in Progress and roll back the unnecessary code path on the next iteration if it complicates verification.

## Templates

- `templates/AGENTS-goal-loop.md`. The section to append to `AGENTS.md`.
- `templates/GOAL.md`. The canonical `GOAL.md` scaffold with Required Capabilities (acceptance checklists), Build Principles, and a Progress section.

## What this skill is not

- Not a replacement for `/goal`. The slash command stays the entry point. This skill structures the inputs around it.
- Not a way to bypass the completion audit. The continuation template's anti-premature-completion guards are correct and you should not try to override them.
- Not a generic project initializer. If the user just wants `AGENTS.md` for normal interactive Codex work, use `/init` instead.
