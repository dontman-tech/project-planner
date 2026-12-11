# Output contract

The plan is only useful if the next reader — a teammate, a future agent, or the user in three weeks — can trust it. This contract makes that possible: fixed paths, fixed IDs, fixed shape.

## 1. Location

Default `docs/planning/` at the repository root. Override with `--out` on `scaffold_plan.py` and pass the same path to `validate_plan.py`.

One plan set per project. If a repo holds several products, give each its own directory (`docs/planning/api/`, `docs/planning/web/`).

## 2. Files

| File | Required | Single source of truth for |
| :--- | :--- | :--- |
| `PLAN.md` | yes | Sections 1–7. Nothing else restates them. |
| `decisions.md` | yes | Architectural and product decisions |
| `risks.md` | yes | Risks and mitigations |
| `open-questions.md` | yes | Unknowns awaiting an answer |
| `assumptions.md` | yes | Things taken as true without confirmation |
| `status.md` | yes | Plan version, milestone rollup, change log |
| `plan.json` | yes | Machine-readable mirror |
| `README.md` | yes | Index and maintenance rules for the doc set |

Do not create additional section files. Splitting the plan across seven files guarantees drift; one `PLAN.md` with seven numbered sections does not.

## 3. `PLAN.md` frontmatter

Simple `key: value` scalars only — no nested maps, no lists, no multi-line strings. The validator parses this with a deliberately dumb reader.

```yaml
---
project: Shift Swap
slug: shift-swap
status: draft            # draft | in-review | approved
owner: Dana Ruiz
target_v1: 2026-02-06
last_updated: 2026-12-11
plan_version: 1
mode: interview          # interview | autopilot | update
---
```

Rules:

- `status: approved` requires zero open blocking questions and a checked security checklist.
- `mode: autopilot` may never be `approved`.
- `last_updated` is an ISO date, not "today".
- Bump `plan_version` on every substantive edit; log the edit in `status.md`.

## 4. Section headings

Exact text matters — the validator matches headings. Sections are `## <n>. <Title>`, subsections `### <Title>`.

```
## 1. Problem & Target User
### Problem Statement / ### Target Users & Roles / ### Success Metrics (v1) / ### Constraints & Assumptions
## 2. Scope & MVP Boundaries
### Feature Prioritization / ### v1 Acceptance Criteria
## 3. User Flows & Interface Structure
### Core User Flows / ### Screen / Command Map
## 4. Data Model & State
### Core Entities & Schema / ### Relationships & Access Rules / ### State, Caching & Sensitive Data
## 5. Architecture & Tech Stack
### System Pattern / ### Tech Stack Decisions / ### External Dependencies & Fallbacks
## 6. Security, Testing & Deployment
### Security Checklist / ### Testing Strategy / ### Deployment & Operations
## 7. Milestones & Task Breakdown
### Milestone 1: ... (through Milestone 4)
```

## 5. ID scheme

| Prefix | Meaning | Lives in |
| :--- | :--- | :--- |
| `REQ-###` | A must-have or nice-to-have feature | `PLAN.md` §2, `plan.json` |
| `AC-###` | Acceptance criterion, Given/When/Then | `PLAN.md` §2, `plan.json` |
| `M#` | Milestone | `PLAN.md` §7, `status.md` |
| `T#.#` | Task inside milestone | `PLAN.md` §7, `plan.json` |
| `DEC-###` | Decision | `decisions.md` |
| `RISK-###` | Risk | `risks.md` |
| `Q-###` | Open question | `open-questions.md` |
| `ASM-###` | Assumption | `assumptions.md` |

IDs are three digits, zero-padded, unique across the whole set, and never reused after deletion. A retired item is marked `superseded` or `dropped`, not removed.

## 6. Traceability

The chain is `REQ → AC → T`. Concretely:

- every `REQ-###` has at least one `AC-###`;
- every `AC-###` is referenced by at least one task in §7;
- every task carries `T<milestone>.<n>` and either an `AC-###` reference or the tag `enabling` for groundwork that no single criterion owns;
- every milestone has a one-line goal and at least one task.

Example task lines:

```markdown
- [ ] **T2.1** `POST /requests` creates a swap request, rejecting duplicates. `AC-003`
- [ ] **T1.2** Add CI workflow running lint and tests on push. `enabling`
```

## 7. Writing style

- Imperative and concrete. "Users sign in with Google" beats "authentication will be handled".
- Numbers instead of adjectives. "Under 2 minutes", "p95 < 300 ms", "max 5 MB", not "fast" or "lightweight".
- One idea per bullet. If a bullet has two "and"s, split it.
- Name the mechanism for every guarantee: "encrypted at rest with the provider's managed keys", not "secure".
- Present tense for what the system does; future tense only for planned work.
- No marketing language, no exclamation marks, no emoji.
- Tables for structured facts (roles, stack, entities, risks); prose for reasoning.

## 8. Unknowns

| Situation | Record as | Effect |
| :--- | :--- | :--- |
| Answer exists, user just has not given it | `Q-###` with a default | Plan may proceed on the default |
| Answer needed before a specific task can start | `Q-###` marked `blocking` | `status` cannot be `approved` |
| You had to choose without asking | `ASM-###` | Listed in the hand-over summary |
| External fact you cannot verify (pricing, limits, law) | `Q-###` + `ASM-###` | Never stated as fact |

Never write "TBD" inside `PLAN.md`. A gap becomes a numbered `Q-` or `ASM-` and gets a default so the plan stays executable.

## 9. `plan.json`

Mirror of the decisions, not of the prose. Same IDs as `PLAN.md`. Written by the agent, checked by the validator for ID consistency.

```json
{
  "plan": {
    "project": "Shift Swap",
    "slug": "shift-swap",
    "status": "draft",
    "owner": "Dana Ruiz",
    "target_v1": "2026-02-06",
    "last_updated": "2026-12-11",
    "plan_version": 1,
    "mode": "interview"
  },
  "problem": {
    "statement": "...",
    "users": [{ "role": "Staff member", "goal": "Swap a shift without a group chat" }],
    "success_metrics": ["Swap confirmed in under 2 minutes"]
  },
  "stack": { "frontend": "React", "backend": "FastAPI", "database": "Postgres", "auth": "Clerk", "hosting": "Fly.io" },
  "requirements": [{ "id": "REQ-001", "title": "Request a swap", "priority": "must", "acceptance": ["AC-001"] }],
  "acceptance_criteria": [
    { "id": "AC-001", "req": "REQ-001", "given": "...", "when": "...", "then": "...", "error_handling": "..." }
  ],
  "entities": [{ "name": "Shift", "primary_key": "id", "fields": ["id", "user_id", "starts_at", "ends_at"] }],
  "milestones": [
    { "id": "M1", "goal": "...", "tasks": [{ "id": "T1.1", "title": "...", "ac": [], "status": "todo" }] }
  ],
  "risks": ["RISK-001"],
  "decisions": ["DEC-001"],
  "open_questions": ["Q-001"],
  "assumptions": ["ASM-001"]
}
```

## 10. Update discipline

When reality moves, the plan moves with it:

1. Edit only the affected sections and registers.
2. Bump `plan_version`, update `last_updated`.
3. Append a row to the change log in `status.md`: date, version, what changed, who.
4. If a decision changed, add a new `DEC-###` and mark the old one `superseded by DEC-00X`. Do not rewrite history.
5. Re-run the validator.

## 11. Never include

- Secret values, tokens, connection strings, private keys. Names of env vars only.
- Real customer or employee data in examples. Use invented, obviously fake records.
- Unverified compliance or legal claims ("GDPR compliant", "HIPAA ready") unless the user asserted them — and then attribute: "Owner states X; unverified."
- Personal opinions presented as requirements. Requirements come from users, constraints, or the owner's decision.
