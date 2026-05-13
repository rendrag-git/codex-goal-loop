# Codex `/goal` Internals

Use this reference when the user asks why `/goal` behaves a certain way or when troubleshooting a stopped or budgeted loop.

These facts were source-verified against Codex CLI 0.128.0 and should be refreshed when behavior matters on a newer version:

- Goals are gated by `Feature::Goals`.
- `create_goal`, `get_goal`, and `update_goal` are registered only when goal tools are enabled.
- `/goal` objective text is capped at 4000 characters (`MAX_THREAD_GOAL_OBJECTIVE_CHARS`).
- The `/goal` TUI path does not expose `token_budget`; it passes no budget to the underlying goal.
- The `create_goal` tool accepts `objective` and optional `token_budget`.
- `create_goal` fails if the thread already has an active goal.
- Continuation prompts wrap the objective as `<untrusted_objective>` and tell the model to treat it as task data.
- That does not make the objective irrelevant. It means durable rules belong in trusted project instructions such as `AGENTS.md`, while the objective should stay short.
- Plan mode can suppress goal continuations.
- There is no practical max-iteration cap beyond completion, budget exhaustion, pause/clear, or interruption.

Refresh commands to run from the current environment when exact version behavior matters:

```bash
codex --version
codex features list
rg -n "MAX_THREAD_GOAL_OBJECTIVE_CHARS|untrusted_objective|token_budget|create_goal|Feature::Goals" <codex-source-or-installed-package>
```

When answering, distinguish verified local facts from assumptions about the user's currently installed Codex version.
