---
description: Plan a build project end to end and write the plan into docs/planning/
argument-hint: "[project idea or path to an existing plan]"
---

Use the project-planner skill for: $ARGUMENTS

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/project-planner/SKILL.md` and follow its workflow exactly.
2. Run Phase 0 recon on this repository before asking anything.
3. Ask in rounds of at most five questions with defaults; if the user says "defaults" or the session is non-interactive, switch to Autopilot mode.
4. Scaffold with `python3 ${CLAUDE_PLUGIN_ROOT}/skills/project-planner/scripts/scaffold_plan.py --name "<Project>" --owner "<Owner>"`.
5. Fill `docs/planning/PLAN.md` and the registers, then run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/project-planner/scripts/validate_plan.py --strict` until it passes.
6. Report what is decided, what is assumed, what is still open, and the next three tasks.
