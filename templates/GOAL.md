# Goal

<!-- One sentence stating the actual product or outcome you want built. Not a task list, not a feature list. The thing that has to exist when the loop is done. -->

<!-- Optional second paragraph: what this is *not*. Helpful for steering away from common collapse modes (e.g. "this is not a folder cleanup", "this is not just a script"). -->

## Target Outcome

<!-- One paragraph describing what the working system looks like for its users. What can they do? What is the experience? Concrete enough that you'd recognize "done" if you saw it. -->

## Required Capabilities

Each capability has a stable local ID and an `Acceptance` checklist. Items are marked complete only when verified evidence is recorded in the Progress section below (`file:line`, command output, artifact path, screenshot, or test-user run).

1. **CAP-1: <Capability name>**
   <One-paragraph description of the capability and what it covers.>

   Acceptance:
   - [ ] CAP-1.1 <concrete deliverable, verifiable from the outside>
   - [ ] CAP-1.2 <concrete deliverable>
   - [ ] CAP-1.3 <concrete deliverable>

2. **CAP-2: <Capability name>**
   <Description>

   Acceptance:
   - [ ] CAP-2.1 <deliverable>
   - [ ] CAP-2.2 <deliverable>

<!-- Add as many capabilities as the goal actually requires. Each one should be:
     - independently verifiable (don't conflate two capabilities into one)
     - product-level, not implementation-level (the loop will figure out the implementation)
     - bounded. if you can't write 3-5 concrete acceptance items, the capability is too vague
-->

## Build Principles

<!-- 4-8 short principles that shape how the loop should approach the work. Examples:
- Preserve <core property>; do not collapse the work back into <common failure mode>.
- Keep <user-facing surface> simple; push complexity into <internal layer>.
- Treat <data class> as proposed until a human accepts it.
- Verify <safety property> with real test users; do not rely on filtered views.
- Keep the assistant useful but non-authoritative.
- Verify behavior in a test environment before claiming readiness.
-->

## Current Source Of Truth

<!-- List the files the loop should treat as canonical. Anything not listed here is reference material only unless explicitly promoted. -->

- `README.md`
- `AGENTS.md`
- <other canonical docs>

## Optional Local State

<!-- If using SQLite, keep it local and gitignored. GOAL.md is canonical if this state disagrees. -->

- Optional state DB: `.goal-loop/state.sqlite`
- Local state mirror command, if the helper is available locally: `python3 scripts/goal_loop.py import-md --goal GOAL.md --db .goal-loop/state.sqlite`

## Progress

Maintained by the active goal loop. Update before taking action on each continuation turn. Every entry must include verified evidence: `file:line` references, artifact paths, command output, test-user run notes, or screenshots. "Should work" claims are not evidence.

Keep entries terse. One line each, evidence by reference. Verbose transcripts compound the per-turn re-read cost.

### Completed

<!-- One line per completed Acceptance item or sub-deliverable.
Format:
- <date>, <Acceptance ID and text, verbatim>. evidence: <artifact path or file:line> (<key result>).
-->

_(none yet)_

### In Progress

<!-- The current work item AND its Bridge note.
The Bridge note must name the Required Capability Acceptance item this work feeds, and the step at which output crosses into product state.
Example:
- Bridge: this <work> feeds CAP-1.1 `<acceptance text>`; output enters <product> state at <step>, not while artifacts remain in <local location>.
- <date>, <current activity>. next: <concrete next action>.
-->

_(none yet)_

### Blockers / Open Questions

<!-- One line each. Include enough detail that a fresh session can act on it.
Examples:
- Blocker: no authenticated test tenant available; cannot start Required Capability 2.
- Open question: should historical content be migrated or only indexed? See Build Principle 7.
-->

_(none yet)_

### Iteration Log

Append-only. One entry per continuation turn.

Format:

```
- YYYY-MM-DD HH:MM, <one-line summary of what this iteration did>. next: <concrete next action>
```

_(none yet)_
