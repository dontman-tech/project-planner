---
name: project-planner
description: Turn a build idea into an approved, testable project plan and write it into the repo as durable documentation. Runs a 7-section planning process (problem and users, MVP scope with acceptance criteria, user flows, data model, architecture and stack, security/testing/deployment, milestones and tasks) and produces docs/planning/ with PLAN.md, a decision log, risk register, open questions, assumptions, status tracker and plan.json. Use when the user asks to plan, scope, spec or kick off a project, define an MVP or v1, write a PRD or project plan, or asks what to build first before coding.
license: MIT
---

# Project Planner

Turn a rough build idea into a plan someone can execute — and leave behind documentation the user, their team, and the next agent can act on.

The plan is not a wish list. It is a set of decisions with evidence: who hurts, what v1 does, what it refuses to do, how it is built, and how you will know it worked.

## When to use this

Use it for a new product, app, CLI, service, or a feature large enough to need its own plan; for rescoping a project that has drifted; or for turning a vague request into an executable backlog.

Do not use it for a bug fix, a rename, a dependency bump, or anything where the diff is obvious. Do not re-plan a project that already has an approved plan in `docs/planning/` — run Update mode instead.

## Non-negotiables

1. **Ask, then infer, then assume.** At most 5 questions per round, each with a proposed default. If the user cannot answer, record an assumption (`ASM-###`) and keep moving. Never stall the whole plan on one unknown.
2. **Never invent facts.** User counts, budgets, dates, legal and compliance claims, and third-party limits come from the user or the repo. Anything else is an explicit assumption or open question.
3. **Every must-have feature is testable.** Each gets a `REQ-###` and at least one `AC-###` written as Given/When/Then, including its failure path.
4. **Every acceptance criterion is owned by a task.** This is checked mechanically at the end, not by vibes.
5. **The repo outranks memory.** Read the manifests, config, migrations and existing docs before asking the user what the stack is.
6. **No secrets, ever.** Record environment variable *names*. Never values, keys, tokens, or personal data.
7. **Re-runs are updates, not rewrites.** Preserve the user's edits, bump `plan_version`, and log the change in `STATUS.md`.

## Workflow

### Phase 0 — Recon (before asking anything)

Inspect the workspace and note what is already true:

- Greenfield or existing? Look for manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `*.csproj`), lockfiles, `Dockerfile`, CI config, migrations, `docs/`, `README`, `.env.example`.
- Read what exists. Extract the stack, conventions, deploy target, existing plans, and constraints (licence, platform, offline needs).
- Pick a mode: **Interview** (default, user is present), **Autopilot** (user asked for no questions or the run is non-interactive), **Update** (a plan already exists in `docs/planning/`).

Then say, in two or three lines, what you found and which mode you are in. Do not narrate file reads beyond that.

### Phase 1 — Frame (Section 1)

Write the problem statement in the template's one-sentence shape:

> [Target user] struggles to [goal] because [root cause], which leads to [negative outcome].

Add roles, 2–4 measurable v1 success metrics, and constraints (platform, connectivity, budget, timeline, assumptions).

**Gate:** the statement names a specific user and a specific pain. If it could describe three different products, ask one clarifying question — do not proceed on a guess.

### Phase 2 — Bound (Section 2)

Split into must-have, nice-to-have, and out-of-scope. Then write acceptance criteria for each must-have, including error handling.

**Gate:** the must-haves are shippable as v1. If there are more than about seven, propose a cut and ask which ones move to v1.1. Out-of-scope must have at least one line — a plan with no exclusions has not been scoped.

### Phase 3 — Shape (Section 3)

Happy path as numbered steps, then edge and failure paths (empty state, auth failure, network/API error), then a screen or command map with routes.

### Phase 4 — Model (Section 4)

Entities, fields, types, constraints, relationships, ownership rules, client vs server state, offline/sync strategy, sensitive fields.

**Gate:** every entity has a primary key, every relationship names both sides, every PII field is flagged with how it is protected.

### Phase 5 — Build (Section 5)

Architecture pattern, one text data-flow diagram, the five-layer stack table, external dependencies with a fallback for each.

**Gate:** every "why" is a reason. "React — team knows it and we need SSR" passes. "React — it is popular" does not.

### Phase 6 — Harden (Section 6)

Security checklist (each item resolved or explicitly waived with a reason), testing strategy at three levels, and deployment: environments, migrations, monitoring, rollback.

**Gate:** there is a stated rollback path and a stated answer for schema changes that lose data.

### Phase 7 — Sequence (Section 7)

Four milestones: skeleton and CI, core end-to-end flow, edge cases and permissions, polish and release. Tasks are checkboxes with IDs, each traceable to an `AC-###` or tagged `enabling` when it is pure groundwork.

**Gate:** milestone 2 alone delivers the core value. If the app is useless until milestone 4, the sequencing is wrong.

### Phase 8 — Write, verify, hand over

```bash
python3 <skill-dir>/scripts/scaffold_plan.py --name "<Project>" --owner "<Owner>" --target-date YYYY-MM-DD
# fill docs/planning/PLAN.md and the registers
python3 <skill-dir>/scripts/validate_plan.py --strict
```

Iterate until the validator is clean, then report:

- what is decided,
- what is assumed (with the assumption IDs),
- what is still open and who owes an answer,
- the next three tasks to start.

## Output contract

Everything lives in `docs/planning/` (override with `--out`):

| File | Purpose |
| :--- | :--- |
| `PLAN.md` | The plan: sections 1–7, canonical and complete |
| `decisions.md` | Decision log, one entry per expensive-to-reverse choice |
| `risks.md` | Risk register with likelihood, impact, mitigation, trigger |
| `open-questions.md` | Unanswered questions, what they block, default if unanswered |
| `assumptions.md` | Assumptions with basis, validation method, impact if wrong |
| `status.md` | Plan version, milestone rollup, change log |
| `plan.json` | Machine-readable mirror for other tools and agents |
| `README.md` | What the doc set is and how to keep it alive |

Full spec: `references/output-contract.md`.

## Modes

**Interview** — ask in rounds of at most five questions (see `references/interview-protocol.md`), each with a default so the user can reply "all defaults". Write nothing until Phase 8, unless the user asks for a running draft.

**Autopilot** — no questions. Infer from the repo and the request, record every gap as an `ASM-###`, keep `status: draft`, and list the blocking questions. Never mark an autopilot plan `approved`.

**Update** — read the existing plan set, diff the request against it, change only the affected sections and registers, bump `plan_version`, append to the change log. Never silently delete a decision; supersede it.

## Reference map

- `references/interview-protocol.md` — question bank, rounds, defaults, how to handle "I don't know"
- `references/template.md` — the canonical section structure this skill fills in
- `references/output-contract.md` — files, frontmatter, ID scheme, traceability, writing style
- `references/quality-gates.md` — definition of done and the review checklist
- `references/examples.md` — a worked, abbreviated plan set to imitate

## Failure modes to avoid

- **The novel.** Fifteen pages of prose, no testable criteria. If a section cannot be checked, cut it.
- **The fog.** "Users", "seamless", "robust", "scalable" with no number, role, or mechanism behind them.
- **The oracle.** Presenting invented specifics (prices, user counts, compliance claims) as fact.
- **The backlog dump.** A task list with no milestones, so nothing tells you whether you are on track.
- **The museum.** Writing the plan and never updating it. `status.md` exists so the plan stays alive; update it when reality moves.
