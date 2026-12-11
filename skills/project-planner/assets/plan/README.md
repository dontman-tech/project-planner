# Planning docs — {{PROJECT}}

This directory is the source of truth for what v1 is, how it is built, and what is still unknown. Read `PLAN.md` first; everything else supports it.

| File | Read it when |
| :--- | :--- |
| `PLAN.md` | You need the plan: problem, scope, flows, data, architecture, hardening, milestones |
| `decisions.md` | You want to know why something is the way it is |
| `risks.md` | You are planning work or a release |
| `open-questions.md` | You are blocked and need to know who owes an answer |
| `assumptions.md` | Something in the plan looks unverified |
| `status.md` | You want to know where the project stands |
| `plan.json` | You are a tool or agent consuming the plan programmatically |

## Keeping it alive

- A decision that changed gets a new `DEC-` entry; the old one is marked `superseded by`.
- A task that changed gets edited in `PLAN.md` §7, and `status.md` gets a change-log row.
- Every substantive edit bumps `plan_version` and `last_updated` in the `PLAN.md` frontmatter.
- Open questions get closed with a date and the answer, not deleted.
- Re-validate after edits: `python3 <skill-dir>/scripts/validate_plan.py --strict`.

## Boundaries

No secrets, tokens, or real personal data in this directory. No requirements that exist only in a chat thread — if it is not here, it is not agreed.
