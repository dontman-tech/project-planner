"""Tests for the project-planner scaffolding and validation scripts.

Run with: python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "project-planner"
SCAFFOLD = SKILL / "scripts" / "scaffold_plan.py"
VALIDATE = SKILL / "scripts" / "validate_plan.py"
EXAMPLE = ROOT / "examples" / "shift-swap" / "docs" / "planning"


def run(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args], capture_output=True, text=True, timeout=120
    )


def validate(directory: Path, *extra: str) -> tuple[dict, int]:
    result = run(VALIDATE, "--dir", str(directory), "--json", *extra)
    return json.loads(result.stdout), result.returncode


class TempDirTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="planner-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)


class ScaffoldTests(TempDirTest):
    def scaffold(self, *args: str) -> subprocess.CompletedProcess:
        return run(SCAFFOLD, "--out", str(self.tmp / "docs" / "planning"), *args)

    def test_creates_full_document_set(self) -> None:
        result = self.scaffold("--name", "Shift Swap", "--owner", "Dana")
        self.assertEqual(result.returncode, 0, result.stderr)
        produced = {p.name for p in (self.tmp / "docs" / "planning").iterdir()}
        self.assertEqual(
            produced,
            {"PLAN.md", "README.md", "decisions.md", "risks.md", "open-questions.md",
             "assumptions.md", "status.md", "plan.json"},
        )

    def test_substitutes_metadata(self) -> None:
        self.scaffold("--name", "Shift Swap", "--owner", "Dana Ruiz", "--target-date", "2027-02-05")
        plan = (self.tmp / "docs" / "planning" / "PLAN.md").read_text()
        self.assertIn('project: "Shift Swap"', plan)
        self.assertIn('owner: "Dana Ruiz"', plan)
        self.assertIn('target_v1: "2027-02-05"', plan)
        self.assertIn('slug: "shift-swap"', plan)
        self.assertNotIn("{{PROJECT}}", plan)
        self.assertNotIn("{{OWNER}}", plan)

    def test_leaves_content_tokens_for_the_author(self) -> None:
        self.scaffold("--name", "Shift Swap")
        plan = (self.tmp / "docs" / "planning" / "PLAN.md").read_text()
        self.assertIn("{{MUST_HAVE_1}}", plan)
        self.assertIn("{{AC_001_GIVEN}}", plan)

    def test_custom_tokens_are_substituted(self) -> None:
        self.scaffold("--name", "API", "--token", "PLATFORM=CLI on Linux")
        plan = (self.tmp / "docs" / "planning" / "PLAN.md").read_text()
        self.assertIn("CLI on Linux", plan)
        self.assertNotIn("{{PLATFORM}}", plan)

    def test_existing_files_are_preserved_without_force(self) -> None:
        self.scaffold("--name", "Shift Swap")
        target = self.tmp / "docs" / "planning" / "PLAN.md"
        target.write_text("hand edited")
        result = self.scaffold("--name", "Shift Swap")
        self.assertIn("skipped", result.stdout)
        self.assertEqual(target.read_text(), "hand edited")

    def test_force_overwrites(self) -> None:
        self.scaffold("--name", "Shift Swap")
        target = self.tmp / "docs" / "planning" / "PLAN.md"
        target.write_text("hand edited")
        self.scaffold("--name", "Shift Swap", "--force")
        self.assertIn("# Project Plan: Shift Swap", target.read_text())

    def test_dry_run_writes_nothing(self) -> None:
        result = self.scaffold("--name", "Shift Swap", "--dry-run")
        self.assertEqual(result.returncode, 0)
        self.assertIn("would create", result.stdout)
        self.assertFalse((self.tmp / "docs").exists())


class ValidatorTests(TempDirTest):
    def setUp(self) -> None:
        super().setUp()
        self.plan = self.tmp / "plan"
        shutil.copytree(EXAMPLE, self.plan)

    def edit(self, filename: str, old: str, new: str) -> None:
        path = self.plan / filename
        text = path.read_text()
        self.assertIn(old, text, f"fixture does not contain {old!r}")
        path.write_text(text.replace(old, new, 1))

    def messages(self, report: dict) -> str:
        return " ".join(f["message"] for f in report["findings"])

    def test_example_plan_passes_strict(self) -> None:
        report, code = validate(self.plan, "--strict")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_missing_file_fails(self) -> None:
        (self.plan / "risks.md").unlink()
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("required file is missing", self.messages(report))

    def test_missing_frontmatter_key_fails(self) -> None:
        self.edit("PLAN.md", 'owner: "Dana Ruiz"\n', "")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("missing 'owner'", self.messages(report))

    def test_placeholder_and_tbd_are_rejected(self) -> None:
        self.edit("PLAN.md", "> Café staff", "> [Target user] TBD Café staff")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("unresolved template placeholder", self.messages(report))
        self.assertIn("TBD/TODO/FIXME", self.messages(report))

    def test_html_comments_are_ignored(self) -> None:
        self.edit("PLAN.md", "# Project Plan: Shift Swap", "<!-- TODO {{TOKEN}} [TBD] -->\n# Project Plan: Shift Swap")
        report, code = validate(self.plan, "--strict")
        self.assertEqual(code, 0, report)

    def test_must_have_without_acceptance_criteria_fails(self) -> None:
        for line in (
            "  * `AC-001` Given a staff member on `/shifts` with a shift starting more than 2 hours from now, when they tap \"Offer to swap\", then the shift appears on `/open` for their site within 1 second and is marked \"Offered\" in their own list.\n",
            "  * `AC-002` Given a shift already offered, when the same staff member opens it again, then the app shows \"Already on the open board\" and offers no second action.\n",
        ):
            self.edit("PLAN.md", line, "")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("REQ-001 has no AC-###", self.messages(report))

    def test_orphaned_acceptance_criterion_fails(self) -> None:
        self.edit("PLAN.md", "* [ ] **T3.5** Add the 24-hour confirmation step and cover it with an E2E test. `AC-006`\n", "")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("AC-006", self.messages(report))
        self.assertIn("not owned by any task", self.messages(report))

    def test_task_without_traceability_fails(self) -> None:
        self.edit("PLAN.md", "status transition. `AC-001`", "status transition.")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("references no AC-###", self.messages(report))

    def test_task_without_id_fails(self) -> None:
        self.edit("PLAN.md", "* [ ] **T4.3** Tag", "* [ ] Tag")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("missing a T<milestone>.<n> id", self.messages(report))

    def test_duplicate_register_id_fails(self) -> None:
        self.edit(
            "decisions.md",
            "## DEC-002 — Clerk email-link auth instead of passwords",
            "## DEC-001 — duplicate entry\n- **Date:** 2026-12-01\n- **Status:** accepted\n"
            "- **Context:** c\n- **Decision:** d\n- **Alternatives considered:** e\n- **Consequences:** f\n\n"
            "## DEC-002 — Clerk email-link auth instead of passwords",
        )
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("already defined", self.messages(report))

    def test_approved_with_blocking_question_fails(self) -> None:
        self.edit("open-questions.md", "| Nothing in v1 | Dana Ruiz | 2027-01-08 |",
                  "| blocking: M3 | Dana Ruiz | 2027-01-08 |")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("blocking question", self.messages(report))

    def test_unchecked_security_item_blocks_approval(self) -> None:
        self.edit("PLAN.md", "* [x] Rate limiting", "* [ ] Rate limiting")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("security checklist item(s) are unchecked", self.messages(report))

    def test_secret_material_is_rejected(self) -> None:
        self.edit("PLAN.md", "### System Pattern",
                  "### System Pattern\n\nExample key: sk-abcdefghijklmnopqrstuvwx\n")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("possible secret", self.messages(report))

    def test_plan_json_must_match_plan_md(self) -> None:
        data = json.loads((self.plan / "plan.json").read_text())
        data["plan"]["status"] = "draft"
        (self.plan / "plan.json").write_text(json.dumps(data, indent=2))
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("does not match PLAN.md", self.messages(report))

    def test_missing_stack_layer_fails(self) -> None:
        self.edit("PLAN.md", "| **Auth** | Clerk, email-link only |", "| **Identity** | Clerk, email-link only |")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("'auth' layer", self.messages(report))

    def test_entity_without_primary_key_fails(self) -> None:
        self.edit("PLAN.md", "| **Site** | `id` | UUID | Primary Key |", "| **Site** | `id` | UUID | Required |")
        report, code = validate(self.plan)
        self.assertEqual(code, 1)
        self.assertIn("entity 'Site' has no primary key", self.messages(report))

    def test_filled_scaffold_validates(self) -> None:
        out = self.tmp / "filled"
        run(SCAFFOLD, "--out", str(out), "--name", "Filled Project")
        for path in out.iterdir():
            path.write_text(re.sub(r"\{\{[A-Z0-9_]+\}\}", "Filled value", path.read_text()))
        report, _ = validate(out)
        self.assertEqual(report["errors"], 0, report)

    def test_scaffolded_plan_fails_until_filled(self) -> None:
        out = self.tmp / "fresh"
        result = run(SCAFFOLD, "--out", str(out), "--name", "Fresh Project")
        self.assertEqual(result.returncode, 0, result.stderr)
        report, code = validate(out)
        self.assertEqual(code, 1)
        self.assertIn("unresolved template token", self.messages(report))
        self.assertNotIn("TBD/TODO/FIXME", self.messages(report))


if __name__ == "__main__":
    unittest.main()
