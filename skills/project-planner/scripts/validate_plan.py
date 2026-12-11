#!/usr/bin/env python3
"""Validate a project-plan document set against the output contract.

Checks structure, completeness, ID traceability (REQ -> AC -> T), register
integrity, plan.json consistency, and accidental secret leakage.

Usage:
    python3 validate_plan.py --dir docs/planning
    python3 validate_plan.py --strict --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_FILES = [
    "PLAN.md",
    "decisions.md",
    "risks.md",
    "open-questions.md",
    "assumptions.md",
    "status.md",
    "plan.json",
]

REQUIRED_META = ["project", "slug", "status", "owner", "target_v1", "last_updated", "plan_version", "mode"]
VALID_STATUS = {"draft", "in-review", "approved"}
VALID_MODES = {"interview", "autopilot", "update"}

SECTION_SPEC = {
    1: ("Problem & Target User", ["Problem Statement", "Target Users & Roles", "Success Metrics", "Constraints & Assumptions"]),
    2: ("Scope & MVP Boundaries", ["Feature Prioritization", "v1 Acceptance Criteria"]),
    3: ("User Flows & Interface Structure", ["Core User Flows", "Screen / Command Map"]),
    4: ("Data Model & State", ["Core Entities & Schema", "Relationships & Access Rules", "State, Caching & Sensitive Data"]),
    5: ("Architecture & Tech Stack", ["System Pattern", "Tech Stack Decisions", "External Dependencies & Fallbacks"]),
    6: ("Security, Testing & Deployment", ["Security Checklist", "Testing Strategy", "Deployment & Operations"]),
    7: ("Milestones & Task Breakdown", []),
}

LEFTOVER_PLACEHOLDERS = [
    "[Project Name]", "[Your Name / Team]", "[YYYY-MM-DD]", "[Feature 1]", "[Feature 2]",
    "[Feature 3]", "[Feature 4]", "[Entity]", "[field_name]", "[Type]", "[Description]",
    "[Required / Min-Max / Enum]", "[initial state]", "[user action]", "[expected outcome]",
    "[invalid input/failure]", "[error behavior]", "[e.g.,", "[TBD]", "[...]", "[TODO]",
]


def template_placeholders() -> set[str]:
    """Bracketed guidance phrases from the canonical template, loaded at runtime."""
    template = Path(__file__).resolve().parent.parent / "references" / "template.md"
    if not template.exists():
        return set()
    text = re.sub(r"```.*?```", "", template.read_text(encoding="utf-8"), flags=re.S)
    found = {m.group(1) for m in re.finditer(r"\[([^\[\]\n]{1,80})\](?!\()", text)}
    return {value for value in found if value.strip() and value.strip().lower() not in {"x", " "}}


LEFTOVER_PLACEHOLDER_SET = {p.strip("[]") for p in LEFTOVER_PLACEHOLDERS} | template_placeholders()

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key block"),
    (re.compile(r"\bsk-[A-Za-z0-9]{16,}"), "OpenAI-style secret key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key id"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
]

BRACKET_RE = re.compile(r"\[([^\[\]\n]{1,80})\](?!\()")
GUIDANCE_HINT_RE = re.compile(r"^(Feature|Metric|Risk) \d+$")

VAGUE_TERMS = ["seamless", "world-class", "cutting-edge", "state-of-the-art", "best-in-class", "robust", "user-friendly"]

TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
REQ_RE = re.compile(r"REQ-(\d{3})")
AC_RE = re.compile(r"AC-(\d{3})")
DEC_RE = re.compile(r"^##\s+(DEC-\d{3})\b(.*)$")
TASK_RE = re.compile(r"^\s*[-*]\s*\[[ xX]\]\s*(.*)$")
MILESTONE_RE = re.compile(r"^###\s+Milestone\s+(\d+)\b(.*)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TASK_ID_RE = re.compile(r"\bT(\d+)\.(\d+)\b")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text.lower())).strip()


@dataclass
class Report:
    findings: list[dict] = field(default_factory=list)

    def add(self, severity: str, file: str, line: int, message: str) -> None:
        self.findings.append({"severity": severity, "file": file, "line": line, "message": message})

    def error(self, file: str, line: int, message: str) -> None:
        self.add("error", file, line, message)

    def warn(self, file: str, line: int, message: str) -> None:
        self.add("warning", file, line, message)

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f["severity"] == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f["severity"] == "warning")


def parse_frontmatter(lines: list[str], report: Report, file: str) -> tuple[dict[str, str], int]:
    if not lines or lines[0].strip() != "---":
        report.error(file, 1, "missing YAML frontmatter block")
        return {}, 0
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        report.error(file, 1, "frontmatter block is not closed with ---")
        return {}, 0
    meta: dict[str, str] = {}
    for idx in range(1, end):
        raw = lines[idx].strip()
        if not raw or raw.startswith("#"):
            continue
        if ":" not in raw:
            report.error(file, idx + 1, f"frontmatter line is not 'key: value': {raw!r}")
            continue
        key, value = raw.split(":", 1)
        meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, end + 1


def find_sections(lines: list[str]) -> dict[int, tuple[int, int]]:
    starts: list[tuple[int, int]] = []
    for i, line in enumerate(lines):
        m = re.match(r"^## (\d)\.\s+\S", line)
        if m:
            starts.append((int(m.group(1)), i))
    ranges: dict[int, tuple[int, int]] = {}
    for pos, (num, start) in enumerate(starts):
        end = starts[pos + 1][1] if pos + 1 < len(starts) else len(lines)
        ranges[num] = (start, end)
    return ranges


def table_rows(lines: list[str], id_pattern: str) -> list[tuple[int, list[str]]]:
    pattern = re.compile(id_pattern)
    rows = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if cells and pattern.match(cells[0]):
            rows.append((i, cells))
    return rows


def check_plan(path: Path, report: Report) -> dict:
    raw = path.read_text(encoding="utf-8")
    # HTML comments are guidance for the author, not plan content.
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), raw, flags=re.S)
    lines = text.splitlines()
    meta, _ = parse_frontmatter(lines, report, path.name)

    for key in REQUIRED_META:
        if not meta.get(key):
            report.error(path.name, 1, f"frontmatter is missing '{key}'")
    if meta.get("status") and meta["status"] not in VALID_STATUS:
        report.error(path.name, 1, f"invalid status '{meta['status']}' (expected one of {sorted(VALID_STATUS)})")
    if meta.get("mode") and meta["mode"] not in VALID_MODES:
        report.error(path.name, 1, f"invalid mode '{meta['mode']}' (expected one of {sorted(VALID_MODES)})")
    for key in ("target_v1", "last_updated"):
        value = meta.get(key, "")
        if value and not DATE_RE.match(value):
            report.error(path.name, 1, f"'{key}' must be an ISO date (YYYY-MM-DD), got {value!r}")
    if DATE_RE.match(meta.get("target_v1", "")) and DATE_RE.match(meta.get("last_updated", "")):
        if meta["target_v1"] < meta["last_updated"]:
            report.warn(path.name, 1, "target_v1 is earlier than last_updated; the target date is stale")
    if meta.get("plan_version") and not meta["plan_version"].isdigit():
        report.error(path.name, 1, "plan_version must be an integer")

    if not re.search(r"^# Project Plan:", text, re.M):
        report.error(path.name, 1, "missing '# Project Plan: <name>' title")

    for i, line in enumerate(lines, start=1):
        if TOKEN_RE.search(line):
            report.error(path.name, i, f"unresolved template token {TOKEN_RE.search(line).group(0)}")
        for placeholder in LEFTOVER_PLACEHOLDERS:
            if placeholder in line:
                report.error(path.name, i, f"unresolved template placeholder {placeholder!r}")
        for match in BRACKET_RE.finditer(line):
            content = match.group(1)
            if not content.strip() or content.strip().lower() == "x":
                continue
            if (
                content in LEFTOVER_PLACEHOLDER_SET
                or content.startswith("e.g.")
                or content.endswith("?")
                or GUIDANCE_HINT_RE.match(content)
            ):
                report.error(path.name, i, f"unresolved template placeholder [{content}]")
        if re.search(r"\b(TBD|TODO|FIXME)\b", line):
            report.error(path.name, i, "TBD/TODO/FIXME is not allowed; record a Q-### or ASM-### instead")
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(line):
                report.error(path.name, i, f"possible secret committed: {label}")

    ranges = find_sections(lines)
    for number, (title, subsections) in SECTION_SPEC.items():
        if number not in ranges:
            report.error(path.name, 1, f"missing section {number}: '{title}'")
            continue
        start, end = ranges[number]
        if not norm(lines[start]).startswith(norm(f"{number}. {title}")) and not norm(lines[start]).startswith(norm(title)):
            report.warn(path.name, start + 1, f"section {number} heading differs from the template title '{title}'")
        headings = [norm(lines[i]) for i in range(start, end) if lines[i].startswith("###")]
        for subsection in subsections:
            if not any(h.startswith(norm(subsection)) for h in headings):
                report.error(path.name, start + 1, f"section {number} is missing subsection '### {subsection}'")

    # --- Section 2: requirements and acceptance criteria -------------------
    req_ids: list[str] = []
    req_ac: dict[str, list[str]] = {}
    req_priority: dict[str, str] = {}
    ac_ids: list[str] = []
    ac_line: dict[str, int] = {}
    if 2 in ranges:
        start, end = ranges[2]
        current: str | None = None
        priority = "must"
        for i in range(start, end):
            line = lines[i]
            lowered = line.lower()
            if "nice-to-have" in lowered:
                priority = "nice"
            elif "out of scope" in lowered:
                priority = "out"
            elif "must-have" in lowered:
                priority = "must"
            for rid in REQ_RE.findall(line):
                rid = f"REQ-{rid}"
                if rid not in req_ac:
                    req_ac[rid] = []
                    req_priority[rid] = priority
                    req_ids.append(rid)
                if line.lstrip().startswith(("*", "-")) and ("**" in line or "`" in line):
                    current = rid
            found_ac = [f"AC-{n}" for n in AC_RE.findall(line)]
            for aid in found_ac:
                if aid not in ac_line:
                    ac_line[aid] = i + 1
                    ac_ids.append(aid)
                if current is None:
                    report.error(path.name, i + 1, f"{aid} is not attached to a REQ-### block")
                else:
                    req_ac[current].append(aid)
                window = " ".join(lines[i:i + 2]).lower()
                if not all(k in window for k in ("given", "when", "then")):
                    report.warn(path.name, i + 1, f"{aid} is not written as Given/When/Then")
        if not req_ids:
            report.error(path.name, start + 1, "no REQ-### requirements defined")
        for rid in req_ids:
            if not req_ac[rid] and req_priority.get(rid) == "must":
                report.error(path.name, start + 1, f"{rid} has no AC-### acceptance criterion")
        if len(req_ac) > 8:
            report.warn(path.name, start + 1, f"{len(req_ac)} requirements is a lot for a v1; consider moving some to v1.1")

    # --- Section 4: entities ----------------------------------------------
    if 4 in ranges:
        start, end = ranges[4]
        entity = None
        entity_lines: dict[str, int] = {}
        has_pk: dict[str, bool] = {}
        for i in range(start, end):
            line = lines[i]
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not cells:
                continue
            name = re.match(r"^\*\*(.+?)\*\*$", cells[0])
            if name:
                entity = name.group(1)
                entity_lines[entity] = i + 1
                has_pk[entity] = False
            if entity and len(cells) > 3 and "primary key" in cells[3].lower():
                has_pk[entity] = True
        for name, ok in has_pk.items():
            if not ok:
                report.error(path.name, entity_lines[name], f"entity '{name}' has no primary key row")
        if not has_pk:
            report.error(path.name, start + 1, "no entities defined in section 4")

    # --- Section 5: stack table -------------------------------------------
    if 5 in ranges:
        start, end = ranges[5]
        block = "\n".join(lines[start:end]).lower()
        for layer in ("frontend", "backend", "database", "auth", "hosting"):
            if f"**{layer}" not in block:
                report.error(path.name, start + 1, f"stack table is missing the '{layer}' layer")

    # --- Section 6: security checklist ------------------------------------
    unchecked_security = 0
    if 6 in ranges:
        start, end = ranges[6]
        checklist = [lines[i] for i in range(start, end) if re.match(r"^\s*[-*]\s*\[[ xX]\]", lines[i])]
        if len(checklist) < 4:
            report.error(path.name, start + 1, "security checklist needs at least 4 items")
        unchecked_security = sum(1 for item in checklist if "[ ]" in item)

    # --- Section 7: milestones and tasks ----------------------------------
    milestone_ids: list[str] = []
    task_ids: list[str] = []
    task_ac_refs: set[str] = set()
    if 7 in ranges:
        start, end = ranges[7]
        current_m: str | None = None
        m_tasks: dict[str, int] = {}
        m_goal: dict[str, bool] = {}
        for i in range(start, end):
            line = lines[i]
            mm = MILESTONE_RE.match(line)
            if mm:
                current_m = f"M{mm.group(1)}"
                milestone_ids.append(current_m)
                m_tasks[current_m] = 0
                m_goal[current_m] = False
                continue
            if current_m and re.match(r"^\s*\*Goal:", line):
                m_goal[current_m] = bool(line.split(":", 1)[1].strip(" *"))
            tm = TASK_RE.match(line)
            if not tm:
                continue
            if current_m is None:
                report.error(path.name, i + 1, "task defined outside a milestone")
                continue
            m_tasks[current_m] += 1
            body = tm.group(1)
            tid = TASK_ID_RE.search(body)
            if not tid:
                report.error(path.name, i + 1, "task is missing a T<milestone>.<n> id")
            else:
                task_ids.append(f"T{tid.group(1)}.{tid.group(2)}")
                if f"M{tid.group(1)}" != current_m:
                    report.warn(path.name, i + 1, f"task id {tid.group(0)} does not match its milestone {current_m}")
            refs = {f"AC-{n}" for n in AC_RE.findall(body)}
            task_ac_refs |= refs
            if not refs and "enabling" not in body.lower():
                report.error(path.name, i + 1, "task references no AC-### and is not tagged 'enabling'")
            for ref in refs:
                if ac_ids and ref not in ac_ids:
                    report.error(path.name, i + 1, f"task references unknown criterion {ref}")
        for mid in milestone_ids:
            if not m_goal.get(mid):
                report.error(path.name, start + 1, f"{mid} has no '*Goal: ...*' line")
            if m_tasks.get(mid, 0) == 0:
                report.error(path.name, start + 1, f"{mid} has no tasks")
        if not milestone_ids:
            report.error(path.name, start + 1, "no milestones defined")
        elif len(milestone_ids) < 3:
            report.warn(path.name, start + 1, "fewer than 3 milestones; the template expects 4")

    if ac_ids:
        orphan = [aid for aid in ac_ids if aid not in task_ac_refs]
        if orphan:
            report.error(path.name, ac_line[orphan[0]], f"acceptance criteria not owned by any task: {', '.join(orphan)}")

    # --- Cross-cutting quality -------------------------------------------
    if meta.get("status") == "approved":
        if unchecked_security:
            report.error(path.name, 1, f"status is approved but {unchecked_security} security checklist item(s) are unchecked")
        if meta.get("mode") == "autopilot":
            report.error(path.name, 1, "an autopilot plan cannot be approved; it contains unconfirmed assumptions")
    words = len(re.findall(r"\w+", text))
    if words > 6000:
        report.warn(path.name, 1, f"plan is {words} words; consider moving detail into tasks or ADRs")
    if words < 400:
        report.warn(path.name, 1, f"plan is only {words} words; likely too thin to execute")
    hits = [t for t in VAGUE_TERMS if re.search(rf"\b{re.escape(t)}\b", text, re.I)]
    if hits:
        report.warn(path.name, 1, f"vague terms in the plan: {', '.join(hits)}")

    return {
        "meta": meta,
        "req_ids": req_ids,
        "req_ac": req_ac,
        "ac_ids": ac_ids,
        "milestone_ids": milestone_ids,
        "task_ids": task_ids,
    }


def check_registers(directory: Path, report: Report, plan: dict) -> None:
    # Decisions
    path = directory / "decisions.md"
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        entries = [i for i, line in enumerate(lines) if DEC_RE.match(line)]
        if not entries:
            report.error(path.name, 1, "no DEC-### entries; every plan makes at least one reversible-expensive choice")
        for pos, start in enumerate(entries):
            end = entries[pos + 1] if pos + 1 < len(entries) else len(lines)
            body = "\n".join(lines[start:end])
            for field_name in ("Date", "Status", "Context", "Decision", "Alternatives considered", "Consequences"):
                if f"**{field_name}:**" not in body:
                    report.error(path.name, start + 1, f"{DEC_RE.match(lines[start]).group(1)} is missing '{field_name}'")

    # Risks
    path = directory / "risks.md"
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        rows = table_rows(lines, r"^RISK-\d{3}$")
        if not rows:
            report.error(path.name, 1, "risk register has no RISK-### rows")
        for line_no, cells in rows:
            if len(cells) < 8:
                report.error(path.name, line_no + 1, "risk row needs 8 columns: ID, risk, likelihood, impact, score, mitigation, trigger, owner")
                continue
            if not cells[5]:
                report.error(path.name, line_no + 1, f"{cells[0]} has no mitigation")
            if not cells[7]:
                report.error(path.name, line_no + 1, f"{cells[0]} has no owner")
            level = {"low": 1, "medium": 2, "med": 2, "high": 3}
            likelihood, impact = cells[2].lower(), cells[3].lower()
            if likelihood not in level or impact not in level:
                report.warn(path.name, line_no + 1, f"{cells[0]} likelihood/impact should be low, medium or high")
            elif cells[4].isdigit() and int(cells[4]) != level[likelihood] * level[impact]:
                report.warn(path.name, line_no + 1, f"{cells[0]} score {cells[4]} does not equal {level[likelihood]}x{level[impact]}")

    # Open questions
    blocking_open = 0
    path = directory / "open-questions.md"
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        for line_no, cells in table_rows(lines, r"^Q-\d{3}$"):
            if len(cells) < 8:
                report.error(path.name, line_no + 1, "question row needs 8 columns: ID, question, why, blocks, owner, needed by, default, status")
                continue
            if cells[7] not in {"open", "answered", "deferred"}:
                report.error(path.name, line_no + 1, f"{cells[0]} status '{cells[7]}' must be open, answered or deferred")
            if not cells[6]:
                report.error(path.name, line_no + 1, f"{cells[0]} needs a default so the plan stays executable")
            if cells[7] == "open" and "blocking" in cells[3].lower():
                blocking_open += 1

    # Assumptions
    path = directory / "assumptions.md"
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        for line_no, cells in table_rows(lines, r"^ASM-\d{3}$"):
            if len(cells) < 5:
                report.error(path.name, line_no + 1, "assumption row needs 5 columns: ID, assumption, basis, how to validate, impact if wrong")
                continue
            if not cells[3]:
                report.error(path.name, line_no + 1, f"{cells[0]} has no validation method")
            if not cells[4]:
                report.error(path.name, line_no + 1, f"{cells[0]} does not state the impact if wrong")

    # Status
    path = directory / "status.md"
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        status_ids = [cells[0] for _, cells in table_rows(lines, r"^M\d+$")]
        plan_ids = plan.get("milestone_ids", [])
        if plan_ids and status_ids and status_ids != plan_ids:
            report.error(path.name, 1, f"milestones {status_ids} do not match PLAN.md {plan_ids}")
        version = next((line for line in lines if "Plan version:" in line), "")
        if version and plan.get("meta", {}).get("plan_version") and plan["meta"]["plan_version"] not in version:
            report.warn(path.name, 1, "plan version differs from PLAN.md frontmatter")
        if "## Change log" not in "\n".join(lines):
            report.error(path.name, 1, "status.md is missing a '## Change log' section")

    meta = plan.get("meta", {})
    if meta.get("status") == "approved" and blocking_open:
        report.error("open-questions.md", 1, f"status is approved but {blocking_open} blocking question(s) are still open")


def check_plan_json(directory: Path, report: Report, plan: dict) -> None:
    path = directory / "plan.json"
    if not path.exists():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.error(path.name, exc.lineno, f"invalid JSON: {exc.msg}")
        return

    meta = data.get("plan", {})
    front = plan.get("meta", {})
    for key in ("project", "status", "owner", "target_v1"):
        if str(meta.get(key, "")) != str(front.get(key, "")):
            report.error(path.name, 1, f"plan.{key} ({meta.get(key)!r}) does not match PLAN.md ({front.get(key)!r})")

    req_ids = {r.get("id") for r in data.get("requirements", [])}
    ac_ids = {a.get("id") for a in data.get("acceptance_criteria", [])}
    if req_ids != set(plan.get("req_ids", [])):
        report.error(path.name, 1, f"requirement ids {sorted(req_ids)} do not match PLAN.md {sorted(plan.get('req_ids', []))}")
    if ac_ids != set(plan.get("ac_ids", [])):
        report.error(path.name, 1, f"acceptance ids {sorted(ac_ids)} do not match PLAN.md {sorted(plan.get('ac_ids', []))}")

    for req in data.get("requirements", []):
        if not req.get("acceptance") and req.get("priority") != "nice":
            report.error(path.name, 1, f"{req.get('id')} has no acceptance criteria in plan.json")
    for ac in data.get("acceptance_criteria", []):
        if ac.get("req") not in req_ids:
            report.error(path.name, 1, f"{ac.get('id')} points at unknown requirement {ac.get('req')!r}")

    ms_ids = [m.get("id") for m in data.get("milestones", [])]
    if ms_ids != plan.get("milestone_ids", []):
        report.error(path.name, 1, f"milestones {ms_ids} do not match PLAN.md {plan.get('milestone_ids', [])}")
    for milestone in data.get("milestones", []):
        if not milestone.get("tasks"):
            report.warn(path.name, 1, f"{milestone.get('id')} has no tasks in plan.json")

    for entity in data.get("entities", []):
        if not entity.get("primary_key"):
            report.error(path.name, 1, f"entity {entity.get('name')!r} has no primary_key")

    for key, prefix in (("risks", "RISK-"), ("decisions", "DEC-"), ("open_questions", "Q-"), ("assumptions", "ASM-")):
        for ref in data.get(key, []):
            if not str(ref).startswith(prefix):
                report.error(path.name, 1, f"{key} entry {ref!r} does not use the {prefix} prefix")


def check_shared_ids(directory: Path, report: Report) -> None:
    """An id must be defined exactly once across the register files."""
    definitions = {
        "decisions.md": r"^##\s+(DEC-\d{3})\b",
        "risks.md": r"^\|\s*(RISK-\d{3})\s*\|",
        "open-questions.md": r"^\|\s*(Q-\d{3})\s*\|",
        "assumptions.md": r"^\|\s*(ASM-\d{3})\s*\|",
    }
    occurrences: dict[str, list[tuple[str, int]]] = {}
    for filename, pattern in definitions.items():
        path = directory / filename
        if not path.exists():
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for ident in re.findall(pattern, line):
                occurrences.setdefault(ident, []).append((filename, line_no))

    for ident, places in occurrences.items():
        if len(places) > 1:
            filename, line_no = places[1]
            first_file, first_line = places[0]
            report.error(filename, line_no, f"{ident} is already defined at {first_file}:{first_line}; ids must be unique")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", "-d", default="docs/planning", help="plan directory (default: docs/planning)")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    parser.add_argument("--quiet", action="store_true", help="only print the summary line")
    args = parser.parse_args(argv)

    directory = Path(args.dir)
    report = Report()

    if not directory.is_dir():
        print(f"error: {directory} does not exist", file=sys.stderr)
        return 1

    for name in REQUIRED_FILES:
        if not (directory / name).is_file():
            report.error(name, 0, "required file is missing")

    plan: dict = {}
    if (directory / "PLAN.md").is_file():
        plan = check_plan(directory / "PLAN.md", report)
    check_registers(directory, report, plan)
    check_plan_json(directory, report, plan)
    check_shared_ids(directory, report)

    failed = report.errors > 0 or (args.strict and report.warnings > 0)
    if args.json:
        print(json.dumps({
            "directory": str(directory),
            "ok": not failed,
            "errors": report.errors,
            "warnings": report.warnings,
            "findings": report.findings,
        }, indent=2))
    else:
        status = "FAIL" if failed else "PASS"
        print(f"{status}  {directory}  —  {report.errors} error(s), {report.warnings} warning(s)")
        if not args.quiet:
            for finding in report.findings:
                location = f"{finding['file']}:{finding['line']}" if finding["line"] else finding["file"]
                print(f"  {finding['severity'].upper():7} {location}  {finding['message']}")
            if failed:
                print("\nFix errors first; warnings matter when --strict is used.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
