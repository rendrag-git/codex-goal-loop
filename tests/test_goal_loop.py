import importlib.util
import sqlite3
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "goal_loop.py"


def load_goal_loop():
    spec = importlib.util.spec_from_file_location("goal_loop", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SAMPLE_GOAL = """# Goal

Build the thing.

## Required Capabilities

1. **CAP-1: Useful product**
   The product works for a real user.

   Acceptance:
   - [ ] CAP-1.1 User can complete the happy path.
   - [x] CAP-1.2 Verification command is documented.

## Progress

### Completed

- 2026-05-13, CAP-1.2 Verification command is documented. evidence: README.md:12.

### In Progress

- Bridge: this implementation feeds CAP-1.1 `User can complete the happy path`; output enters product state when the smoke test passes.
- 2026-05-13, wiring happy path. next: run smoke test.

### Blockers / Open Questions

_(none yet)_
"""


class GoalLoopTests(unittest.TestCase):
    def test_audit_accepts_state_tracker_with_bridge_and_evidence(self):
        goal_loop = load_goal_loop()

        report = goal_loop.audit_goal_text(SAMPLE_GOAL)

        self.assertEqual(report["summary"]["errors"], 0)
        self.assertEqual(report["summary"]["warnings"], 0)
        self.assertEqual(report["acceptance_items"][0]["id"], "CAP-1.1")
        self.assertIs(report["acceptance_items"][1]["checked"], True)


    def test_audit_flags_missing_bridge_verbose_progress_and_checked_without_evidence(self):
        goal_loop = load_goal_loop()
        noisy_line = " ".join(["ran command output"] * 35)
        goal = SAMPLE_GOAL.replace(
            "- Bridge: this implementation feeds CAP-1.1 `User can complete the happy path`; output enters product state when the smoke test passes.\n",
            "",
        ).replace(
            "- 2026-05-13, CAP-1.2 Verification command is documented. evidence: README.md:12.",
            "- 2026-05-13, CAP-1.2 Verification command is documented.",
        ).replace(
            "- 2026-05-13, wiring happy path. next: run smoke test.",
            f"- 2026-05-13, {noisy_line}. next: run smoke test.",
        )

        report = goal_loop.audit_goal_text(goal)
        codes = {finding["code"] for finding in report["findings"]}

        self.assertIn("missing_bridge", codes)
        self.assertIn("verbose_progress", codes)
        self.assertIn("checked_without_evidence", codes)
        self.assertEqual(report["summary"]["errors"], 2)


    def test_init_db_and_import_goal_items(self):
        goal_loop = load_goal_loop()
        with self.subTest("sqlite import"):
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                db_path = tmp_path / "state.sqlite"
                goal_path = tmp_path / "GOAL.md"
                goal_path.write_text(SAMPLE_GOAL)

                goal_loop.init_db(db_path)
                result = goal_loop.import_markdown(goal_path, db_path)

                self.assertEqual(result["imported_acceptance_items"], 2)
                with sqlite3.connect(db_path) as conn:
                    rows = conn.execute(
                        "select local_id, title, status from acceptance_items order by local_id"
                    ).fetchall()

                self.assertEqual(
                    rows,
                    [
                        ("CAP-1.1", "User can complete the happy path.", "open"),
                        ("CAP-1.2", "Verification command is documented.", "verified"),
                    ],
                )


    def test_audit_reports_sqlite_markdown_status_mismatch(self):
        goal_loop = load_goal_loop()
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_path = tmp_path / "state.sqlite"
            goal_path = tmp_path / "GOAL.md"
            goal_path.write_text(SAMPLE_GOAL)

            goal_loop.init_db(db_path)
            goal_loop.import_markdown(goal_path, db_path)
            with sqlite3.connect(db_path) as conn:
                conn.execute(
                    "update acceptance_items set status = 'blocked' where local_id = 'CAP-1.1'"
                )

            report = goal_loop.audit_goal_text(SAMPLE_GOAL, db_path=db_path)
            mismatches = [f for f in report["findings"] if f["code"] == "status_mismatch"]

        self.assertTrue(mismatches)
        self.assertIn("GOAL.md is canonical", mismatches[0]["message"])

    def test_audit_reports_unreadable_sqlite_file(self):
        goal_loop = load_goal_loop()
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            bad_db = Path(tmp) / "state.sqlite"
            bad_db.write_text("not a sqlite database")

            report = goal_loop.audit_goal_text(SAMPLE_GOAL, db_path=bad_db)

        codes = {finding["code"] for finding in report["findings"]}
        self.assertIn("db_unreadable", codes)
        self.assertEqual(report["summary"]["warnings"], 1)


if __name__ == "__main__":
    unittest.main()
