<!--
Append this section to your project's AGENTS.md. It encodes the conventions
the Codex `/goal` ralph loop should follow when pursuing a goal whose objective
references GOAL.md.
-->

## Goal-Loop Conventions

When a thread has an active Codex `/goal` whose objective references `GOAL.md`, treat the file as the source of truth for the loop. The objective string is wrapped as untrusted data by the runtime, so durable rules live here, not in the objective.

Re-read `GOAL.md` at the start of every continuation turn before deciding what to do. Do not work from memory of prior iterations — the file is canonical.

Maintain a `## Progress` section at the bottom of `GOAL.md`. Each iteration, before taking action, append or update entries with:

- Completed this turn, with `file:line` references, artifact paths, or command output as evidence.
- In progress, with the next concrete action, including a **Bridge note** that names the Required Capability Acceptance item the current work feeds and the step at which output crosses into product state (e.g. a list row, an indexed record, a deployed endpoint).
- Blockers and open questions, with enough detail that a fresh session can resume.

Keep Progress entries terse: one line per iteration, evidence by reference (path or commit), not by transcript. Verbose entries compound the per-turn re-read cost and will OOM research-style subagents.

For any subtask with two or more independent threads of investigation, dispatch parallel subagents per the engineering-behavior rules above. Do not serialize independent work inside the goal loop.

Verify before marking any checklist item complete. Run the test, read the diff, confirm the output. No "should work" claims in the Progress section — only verified evidence.

Only call `update_goal { status: "complete" }` when every requirement in `GOAL.md` is checked off in Progress with evidence. Budget exhaustion, elapsed effort, or a plausible final answer are not completion signals.

If the same fix fails twice, stop and write the blocker into `GOAL.md` Progress instead of trying a third variant. The loop will pick up the blocker on the next iteration with fresh context.

Resist scope drift toward whatever produced the most evidence last iteration. After completing a local sub-task, the next iteration's "next action" must either advance a different Required Capability Acceptance item or write the explicit blocker preventing that pivot. Do not stack further refinements on the same local branch without recording why.

Do not add concurrency, caching, or alternate code paths until a baseline run has actually demonstrated the need. Premature optimization adds untested paths that mask real bugs in produced data.

To set a token budget on the loop (the `/goal` TUI does not surface this), ask in chat: "Use the create_goal tool with objective '...' and token_budget N". The model's `create_goal` tool accepts `token_budget`; the slash command does not.
