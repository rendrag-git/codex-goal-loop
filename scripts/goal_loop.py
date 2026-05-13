#!/usr/bin/env python3
"""Audit and mirror Codex goal-loop state without rewriting GOAL.md."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "templates" / "goal-state.schema.sql"
STATUS_FROM_CHECKED = {True: "verified", False: "open"}


def _line_number(text: str, needle: str) -> int:
    offset = text.find(needle)
    if offset < 0:
        return 0
    return text.count("\n", 0, offset) + 1


def _section(text: str, heading: str) -> str:
    lines = text.splitlines()
    start_index = None
    level = 0
    for index, line in enumerate(lines):
        match = re.match(r"^(?P<marks>#{2,6})\s+(?P<title>.+?)\s*$", line)
        if match and match.group("title") == heading:
            start_index = index + 1
            level = len(match.group("marks"))
            break
    if start_index is None:
        return ""

    end_index = len(lines)
    for index in range(start_index, len(lines)):
        match = re.match(r"^(?P<marks>#{2,6})\s+", lines[index])
        if match and len(match.group("marks")) <= level:
            end_index = index
            break
    return "\n".join(lines[start_index:end_index])


def parse_acceptance_items(text: str) -> list[dict[str, object]]:
    items = []
    current_capability = ""
    capability_pattern = re.compile(r"^\d+\.\s+\*\*(?:(?P<id>[A-Z][A-Z0-9]+-\d+):\s*)?(?P<title>[^*]+)\*\*")
    item_pattern = re.compile(r"^\s*-\s+\[(?P<mark>[ xX])\]\s+(?:(?P<id>[A-Z][A-Z0-9]+-\d+(?:\.\d+)?)\s+)?(?P<title>.+?)\s*$")

    for line_no, line in enumerate(text.splitlines(), start=1):
        cap_match = capability_pattern.match(line)
        if cap_match:
            current_capability = cap_match.group("id") or ""
            continue

        item_match = item_pattern.match(line)
        if not item_match:
            continue

        title = item_match.group("title").strip()
        local_id = item_match.group("id") or f"line-{line_no}"
        checked = item_match.group("mark").lower() == "x"
        capability_id = current_capability or local_id.split(".", 1)[0]
        items.append(
            {
                "id": local_id,
                "capability_id": capability_id,
                "title": title,
                "checked": checked,
                "line": line_no,
                "status": STATUS_FROM_CHECKED[checked],
            }
        )
    return items


def _progress_lines(text: str) -> list[tuple[int, str]]:
    progress = _section(text, "Progress")
    lines = []
    base_line = _line_number(text, "## Progress")
    for index, line in enumerate(progress.splitlines(), start=base_line):
        stripped = line.strip()
        if stripped.startswith("- "):
            lines.append((index, stripped))
    return lines


def _has_evidence(progress_line: str) -> bool:
    lowered = progress_line.lower()
    return "evidence:" in lowered or re.search(r"\b[\w./-]+:\d+\b", progress_line) is not None


def _db_statuses(db_path: Path) -> dict[str, str]:
    if not db_path.exists():
        return {}
    with sqlite3.connect(db_path) as conn:
        return dict(conn.execute("select local_id, status from acceptance_items"))


def audit_goal_text(text: str, db_path: Path | None = None) -> dict[str, object]:
    items = parse_acceptance_items(text)
    progress = _progress_lines(text)
    progress_text = "\n".join(line for _, line in progress)
    findings = []

    if "## Required Capabilities" not in text:
        findings.append(
            {
                "severity": "error",
                "code": "missing_required_capabilities",
                "line": 0,
                "message": "GOAL.md needs a Required Capabilities section.",
            }
        )
    if "## Progress" not in text:
        findings.append(
            {
                "severity": "error",
                "code": "missing_progress",
                "line": 0,
                "message": "GOAL.md needs a Progress section.",
            }
        )

    in_progress = _section(text, "In Progress")
    if in_progress and "Bridge:" not in in_progress:
        findings.append(
            {
                "severity": "error",
                "code": "missing_bridge",
                "line": _line_number(text, "### In Progress"),
                "message": "In Progress needs a Bridge note that maps current work to an acceptance item.",
            }
        )

    for line_no, line in progress:
        if len(line) > 300:
            findings.append(
                {
                    "severity": "warning",
                    "code": "verbose_progress",
                    "line": line_no,
                    "message": "Progress entries should be one-line state pointers, not transcript text.",
                }
            )

    for item in items:
        if item["checked"] and item["id"] not in progress_text:
            findings.append(
                {
                    "severity": "error",
                    "code": "checked_without_evidence",
                    "line": item["line"],
                    "message": f"{item['id']} is checked but no matching evidence entry mentions it.",
                }
            )
        elif item["checked"]:
            item_lines = [line for _, line in progress if str(item["id"]) in line]
            if not any(_has_evidence(line) for line in item_lines):
                findings.append(
                    {
                        "severity": "error",
                        "code": "checked_without_evidence",
                        "line": item["line"],
                        "message": f"{item['id']} is checked but its progress entry has no evidence pointer.",
                    }
                )

    if db_path is not None:
        try:
            db_statuses = _db_statuses(Path(db_path))
        except sqlite3.Error as exc:
            findings.append(
                {
                    "severity": "warning",
                    "code": "db_unreadable",
                    "line": 0,
                    "message": f"Could not read SQLite state DB: {exc}. GOAL.md is canonical.",
                }
            )
            db_statuses = {}
        for item in items:
            db_status = db_statuses.get(str(item["id"]))
            if db_status and db_status != item["status"]:
                findings.append(
                    {
                        "severity": "warning",
                        "code": "status_mismatch",
                        "line": item["line"],
                        "message": f"{item['id']} is {item['status']} in GOAL.md but {db_status} in SQLite. GOAL.md is canonical.",
                    }
                )

    errors = sum(1 for item in findings if item["severity"] == "error")
    warnings = sum(1 for item in findings if item["severity"] == "warning")
    return {
        "summary": {"errors": errors, "warnings": warnings},
        "acceptance_items": items,
        "findings": findings,
    }


def init_db(db_path: Path) -> None:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text()
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema)
        conn.execute(
            "insert or replace into state_refs(key, value) values (?, ?)",
            ("canonical_source", "GOAL.md"),
        )


def import_markdown(goal_path: Path, db_path: Path) -> dict[str, int]:
    goal_path = Path(goal_path)
    db_path = Path(db_path)
    init_db(db_path)
    text = goal_path.read_text()
    items = parse_acceptance_items(text)

    with sqlite3.connect(db_path) as conn:
        for item in items:
            if item["capability_id"]:
                conn.execute(
                    """
                    insert into capabilities(local_id, title, source_path)
                    values (?, ?, ?)
                    on conflict(local_id) do update set updated_at = current_timestamp
                    """,
                    (item["capability_id"], item["capability_id"], str(goal_path)),
                )
            conn.execute(
                """
                insert into acceptance_items(local_id, capability_id, title, status, source_path)
                values (?, ?, ?, ?, ?)
                on conflict(local_id) do update set
                  capability_id = excluded.capability_id,
                  title = excluded.title,
                  status = excluded.status,
                  source_path = excluded.source_path,
                  updated_at = current_timestamp
                """,
                (
                    item["id"],
                    item["capability_id"],
                    item["title"],
                    item["status"],
                    str(goal_path),
                ),
            )
    return {"imported_acceptance_items": len(items)}


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit and mirror Codex goal-loop state.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Audit GOAL.md and optional SQLite state.")
    audit.add_argument("--goal", default="GOAL.md")
    audit.add_argument("--db")

    init = subparsers.add_parser("init-db", help="Create the optional SQLite state DB.")
    init.add_argument("--db", default=".goal-loop/state.sqlite")

    import_cmd = subparsers.add_parser("import-md", help="Import acceptance IDs from GOAL.md into SQLite.")
    import_cmd.add_argument("--goal", default="GOAL.md")
    import_cmd.add_argument("--db", default=".goal-loop/state.sqlite")

    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "audit":
        goal_path = Path(args.goal)
        report = audit_goal_text(goal_path.read_text(), Path(args.db) if args.db else None)
        _print_json(report)
        return 1 if report["summary"]["errors"] else 0
    if args.command == "init-db":
        init_db(Path(args.db))
        _print_json({"db": args.db, "status": "created"})
        return 0
    if args.command == "import-md":
        _print_json(import_markdown(Path(args.goal), Path(args.db)))
        return 0

    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
