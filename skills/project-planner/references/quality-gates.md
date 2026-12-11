# Quality gates

A gate is a stop-and-check. If a gate fails, fix the plan or ask the user — do not write past it.

## Gates

| Gate | After | Exit criteria |
| :--- | :--- | :--- |
| **G0 Recon** | Phase 0 | Mode chosen; stack and constraints read from the repo, not guessed; existing plans found or confirmed absent |
| **G1 Frame** | Phase 1 | One-sentence problem naming a specific user and pain; roles table filled; 2–4 numeric success metrics; constraints listed |
| **G2 Bound** | Phase 2 | 3–7 must-haves, each with `REQ-` and at least one Given/When/Then `AC-`; out-of-scope non-empty; every must-have has an error path |
| **G3 Shape & Model** | Phases 3–4 | Happy path, three failure paths, screen/command map; every entity has a primary key; ownership rules stated; PII flagged |
| **G4 Build & Harden** | Phases 5–6 | Five stack layers with real reasons; every external dependency has a fallback; security checklist resolved or waived with reason; rollback path stated |
| **G5 Sequence & Verify** | Phases 7–8 | Four milestones with goals; every task has an ID and an `AC-` or `enabling` tag; validator clean with `--strict` |

## Definition of done

The plan is done when all of these are true:

- [ ] A new engineer could start task `T1.1` without asking a question.
- [ ] Every must-have feature has at least one testable criterion, including its failure behaviour.
- [ ] Nothing in the plan is `TBD`; every gap is a numbered question or assumption with a default.
- [ ] Out-of-scope is explicit, and it contains something the user actually wanted.
- [ ] The data model can support every must-have without a schema rewrite.
- [ ] Each stack choice has a reason that survives the question "why not the boring alternative?".
- [ ] The security checklist is resolved or has a written waiver.
- [ ] There is a rollback path that takes under five minutes.
- [ ] Milestone 2 delivers the core value on its own.
- [ ] `validate_plan.py --strict` exits 0.
- [ ] The hand-over summary states what is assumed and what is open.

## Review checklist (use in Update mode, or when reviewing someone else's plan)

**Fatal**

- Problem statement describes a solution, not a pain ("we need a React dashboard").
- No acceptance criteria, or criteria that cannot fail ("works well").
- Must-haves that require the nice-to-haves to function.
- Secrets, credentials, or real personal data in the docs.
- `status: approved` with open blocking questions.

**Serious**

- Entities without primary keys, or relationships described from one side only.
- Auth mentioned but authorization rules never stated.
- External dependency with no fallback and no rate-limit or cost note.
- Migrations strategy absent in a plan that changes schema.
- Tasks with no ID or no traceable criterion.

**Minor**

- Stack table reasons that restate the choice.
- Success metrics with no number.
- Milestones that are really task groups, not delivery points.
- Duplicated content between `PLAN.md` and the registers.

## Common defects and the fix

| Defect | Symptom | Fix |
| :--- | :--- | :--- |
| Scope fog | 14 must-haves, no exclusions | Force a v1 cut; move the rest to v1.1 with a trigger condition |
| Untestable AC | "Users can manage their profile" | Rewrite as Given/When/Then with a specific field and a failure case |
| Architecture astronautics | Microservices, queues, and a data lake for a 3-screen app | Match the pattern to the smallest thing that ships |
| Permission hole | "Users see their data" and nothing else | Add a per-route ownership check task and an `AC-` for the 403 path |
| Phantom integration | Third-party service with no account, key, or limit noted | Add a `Q-` for access and an `ASM-` for the assumed limit |
| Zombie plan | `last_updated` older than the last release | Run Update mode, bump version, log the change |
