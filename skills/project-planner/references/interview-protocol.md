# Interview protocol

The interview exists to remove the three or four unknowns that would otherwise poison the whole plan. It is not a questionnaire. Every question must change what gets written.

## Rules

1. **At most five questions per round.** More than that and the user answers the first two and skims the rest.
2. **Every question ships with a proposed default.** The user can reply "defaults" and the plan proceeds.
3. **One decision per question.** No compound questions, no jargon, no "and also".
4. **Ask only what you cannot infer.** Check the repo and the conversation first. If the answer is in `package.json`, do not ask.
5. **Never ask what does not change the plan.** If both answers lead to the same document, drop the question.
6. **Stop asking once the gates in `quality-gates.md` can be met.** Four rounds is the ceiling for a normal project.
7. **Write nothing until the end**, unless the user asks for a running draft. Answering questions while a document shifts under them is disorienting.

Offer this up front, in one line: *"I'll ask about 15 questions in four short rounds, each with a default you can accept. Say 'defaults' at any point and I'll fill the rest in as labelled assumptions."*

## Round 1 — Frame

| # | Question | Default if unanswered | Ask only if |
| :--- | :--- | :--- | :--- |
| 1 | What breaks today, for whom, and what does it cost them? | Derived from the user's request; if too thin to derive, this is a blocking `Q-` | Always |
| 2 | Who are the roles that use it, and what does each need to do? | One end user plus one admin | Always |
| 3 | What does success look like 30 days after v1 ships, in numbers? | Core workflow completes end-to-end in one session, no data loss | Always |
| 4 | Where does it run, and must it work offline? | Web app, online only | Always |
| 5 | Deadline, budget, and who builds it? | 4-week solo build, free-tier hosting | Always |

## Round 2 — Bound

| # | Question | Default if unanswered | Ask only if |
| :--- | :--- | :--- | :--- |
| 6 | What are the three to five things a user must be able to do in v1? | The obvious happy path of the stated problem | Always |
| 7 | What are you deliberately not building in v1? | Integrations, mobile apps, reporting, bulk import | Always |
| 8 | Who logs in, and how? | Email + password via a managed auth provider; admin role separate | The product has any per-user data |
| 9 | Who may read and write whose records? | Owners see their own; admins see all | Multi-user data exists |
| 10 | Which existing systems must it talk to (billing, email, calendar, internal API)? | Email only | Always |

## Round 3 — Model and build

| # | Question | Default if unanswered | Ask only if |
| :--- | :--- | :--- | :--- |
| 11 | What are the core objects, and which fields matter on each? | Derived from round 2 features | Always |
| 12 | Any sensitive or regulated data (health, payment, minors, location)? Retention or deletion rules? | Email and display name only; delete on request | Always |
| 13 | Stack constraints: existing code, team skills, hosting you already pay for? | Infer from repo; otherwise boring and mainstream | Always |
| 14 | Third-party services with real cost or rate limits? | None beyond auth and email | Always |
| 15 | Does anything need offline use, real-time sync, or multi-device conflict handling? | Online only, last-write-wins | Platform is mobile/desktop, or users are field/offline workers |

## Round 4 — Harden and sequence

| # | Question | Default if unanswered | Ask only if |
| :--- | :--- | :--- | :--- |
| 16 | Environments and deploy process: who ships, and how often? | Local → preview → production, owner ships, on merge | Always |
| 17 | What must never break (money, data loss, legal deadline)? | No silent data loss; no money movement in v1 | Always |
| 18 | Testing expectations: unit only, or E2E on critical flows? | Unit on logic, one E2E on the happy path | Always |
| 19 | How will you know it is down? Monitoring, alerts, on-call? | Hosted uptime check + error tracking; owner is on-call | Always |
| 20 | Any hard dates or review checkpoints? | Target date from round 1, weekly review | Always |

## Deriving answers from the repo

Check before asking. Cite what you found so the user can correct it.

| Signal | Source | Answer it gives |
| :--- | :--- | :--- |
| Language, framework, versions | `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `*.csproj`, `Gemfile` | Stack |
| Deploy target | `Dockerfile`, `vercel.json`, `fly.toml`, `app.yaml`, `.github/workflows/*` | Hosting / CI |
| Data shape | `migrations/`, `schema.prisma`, `models/`, `db/` | Entities and constraints |
| Auth | Dependency list, `middleware`, `auth/` | Auth approach |
| Required env | `.env.example`, config modules | External services (names only) |
| Conventions | `README`, `CONTRIBUTING`, linter config, existing tests | Testing and style expectations |
| Existing plans | `docs/`, `*.md` at root, issue templates | Update mode, prior decisions |

## Handling difficult answers

| The user says | Do this |
| :--- | :--- |
| "I don't know" | Propose the default, state the consequence of each option in one line, record `ASM-###` if they still cannot choose |
| "Just pick" | Pick the default, record `ASM-###` with the reason, mention it in the hand-over |
| "Whatever is fastest" | Optimise for time-to-first-working-flow; record that as a constraint, not a preference |
| "All of it" (scope) | Force a cut: "Which two of these five would you ship first?" — record the rest as nice-to-have |
| "Make it scalable" | Ask for the number: users, requests, or records in 12 months. Without a number it is not a requirement |
| A long unstructured dump | Extract the decisions, list what you inferred, ask only about contradictions |
| Silence / non-interactive | Switch to Autopilot mode, mark everything inferred as `ASM-`, keep `status: draft` |

## Closing the interview

Before writing, restate in at most eight bullets what you are about to commit to, and ask for one confirmation. Then write. This single checkpoint prevents the most expensive failure: a beautifully documented plan for the wrong product.
