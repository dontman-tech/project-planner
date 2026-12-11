# Project Planner

This extension adds a structured planning process for any build project.

When the user asks to plan, scope, spec, or kick off a project, define an MVP or v1, write a PRD, or asks what to build first before coding:

1. Read `skills/project-planner/SKILL.md` (relative to this extension) and follow it exactly.
2. Use `skills/project-planner/references/` for the question bank, output contract, quality gates and the canonical template.
3. Use `skills/project-planner/scripts/scaffold_plan.py` to create the doc set and `validate_plan.py` to check it.

The `/plan` command does the same thing with an argument, for example: `/plan a shift-swapping app for café staff`.

Output goes to `docs/planning/` in the user's project: `PLAN.md`, `decisions.md`, `risks.md`, `open-questions.md`, `assumptions.md`, `status.md`, `plan.json`, `README.md`.

Do not invent facts about the user's business, budget, users or legal obligations. Unknowns become numbered questions or assumptions, each with a default.
