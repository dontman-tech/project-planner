# Repository notes

Portable planning skill: one `skills/project-planner/` directory serves Claude Code (plugin + skill), Gemini CLI (extension + skill), Kimi Code, Cursor, and any `AGENTS.md` agent.

## Commands

```bash
python3 -m unittest discover -s tests -v                       # full suite, stdlib only
python3 skills/project-planner/scripts/validate_plan.py --dir examples/shift-swap/docs/planning --strict
gemini extensions validate .                                   # checks gemini-extension.json
```

## Invariants

- `skills/project-planner/` must stay self-contained: no imports outside the standard library, no paths outside the skill directory.
- `references/template.md` is the canonical section structure. The validator derives its leftover-placeholder vocabulary from it at runtime, so editing the template changes validation behaviour.
- `assets/plan/` and `references/output-contract.md` must agree on file names, heading text and ID prefixes. Changing one means changing the other, plus `scripts/validate_plan.py` and the tests.
- `examples/shift-swap/` must pass `--strict` with zero findings; it is the test fixture and the quality reference.
- No secrets, real personal data, or invented facts (user counts, prices, compliance claims) in docs or examples.

## Gotchas

- The validator ignores HTML comments, so scaffold guidance can mention tokens and TBD without failing.
- Task lines must carry `T<milestone>.<n>` and either an `AC-###` or the tag `enabling`; the milestone number in the task ID must match its heading.
- `status: approved` requires every security checklist item checked, no open blocking question, and `mode` other than `autopilot`.
- Gemini TOML commands use `{{args}}`; Claude commands use `$ARGUMENTS` and `${CLAUDE_PLUGIN_ROOT}`.
