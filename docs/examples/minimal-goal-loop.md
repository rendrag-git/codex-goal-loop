# Minimal Markdown Goal Loop

Use this when you want no extra tooling.

## Files

- `AGENTS.md`: durable loop rules.
- `GOAL.md`: outcome, acceptance, evidence, blockers, and current state.

## GOAL.md Shape

```markdown
# Goal

Ship a working CLI that imports a CSV, validates each row, and writes a clean JSON export.

This is not a rewrite of the whole app. The goal is the import/export path only.

## Target Outcome

A user can run one command against a CSV fixture and get a validated JSON file plus clear errors for bad rows.

## Required Capabilities

1. **CAP-1: CSV import**

   Acceptance:
   - [ ] CAP-1.1 Valid CSV rows are parsed into typed records.
   - [ ] CAP-1.2 Bad rows produce row-numbered errors.

2. **CAP-2: JSON export**

   Acceptance:
   - [ ] CAP-2.1 Parsed records write to the documented JSON shape.
   - [ ] CAP-2.2 The export command is covered by a fixture test.

## Current Source Of Truth

- `README.md`
- `AGENTS.md`
- `docs/import-format.md`

## Progress

### Completed

_(none yet)_

### In Progress

- Bridge: this parser work feeds CAP-1.1 `Valid CSV rows are parsed into typed records`; output enters product state when the fixture test reads the generated records.
- 2026-05-13, drafting parser test. next: run the failing fixture test.

### Blockers / Open Questions

_(none yet)_
```

## /goal Command

```text
/goal Pursue the current goal in GOAL.md under the Goal-Loop Conventions in AGENTS.md. Re-read GOAL.md before each iteration, keep its state concise, verify before checking acceptance items, and call update_goal complete only when every acceptance item is proven with evidence.
```

## Keep It Healthy

- Keep `Progress` short.
- Record evidence by path, line, command, artifact, or run ID.
- Check boxes only after evidence exists.
- Stop after two failed fixes and write the blocker.
