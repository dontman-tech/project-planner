# Project Planner

A planning skill and plugin for coding agents. Point it at a build idea — or at a repo that has one half-built — and it runs a structured planning process, asks only the questions that change the outcome, and writes the whole plan into `docs/planning/` as documentation you can act on.

Works as an **Agent Skill** (`SKILL.md`), a **Claude Code plugin**, a **Gemini CLI extension**, and a **Kimi Code skill** — the same files serve all of them.

## What it produces

| File | What it holds |
| :--- | :--- |
| `PLAN.md` | Problem and users, MVP scope with acceptance criteria, flows, data model, architecture, security/testing/deployment, milestones and tasks |
| `decisions.md` | Decision log — one entry per expensive-to-reverse choice, with alternatives and consequences |
| `risks.md` | Risk register with likelihood, impact, score, mitigation, early-warning trigger, owner |
| `open-questions.md` | Unknowns with what they block, who owes an answer, and a default so work never stalls |
| `assumptions.md` | Things taken as true, with basis, validation method, and impact if wrong |
| `status.md` | Plan version, milestone rollup, change log |
| `plan.json` | Machine-readable mirror for other tools and agents |
| `README.md` | What the doc set is and how to keep it alive |

Everything is checked by a validator: required sections, no leftover placeholders, `REQ → AC → T` traceability, register integrity, `plan.json` consistency, and accidental secret leakage.

## The process

| Phase | Question it answers | Gate |
| :--- | :--- | :--- |
| 0. Recon | What already exists? | Stack and constraints read from the repo, not guessed |
| 1. Frame | Who hurts, and how badly? | Problem names a specific user and a specific pain |
| 2. Bound | What is v1, and what is not? | 3–7 must-haves, each with Given/When/Then criteria |
| 3. Shape | How does the user move through it? | Happy path plus three failure paths |
| 4. Model | What is stored, and who may touch it? | Every entity has a primary key; permissions stated |
| 5. Build | What is it made of, and why? | Five stack layers with reasons; fallback per dependency |
| 6. Harden | How does it fail safely? | Rollback path and migration strategy stated |
| 7. Sequence | In what order does it ship? | Milestone 2 delivers core value on its own |
| 8. Write | Is it documented and checkable? | Validator passes with `--strict` |

The section structure follows `Software Project Planning Template.md` (the original upload, kept at the repo root). The skill ships a working copy at `skills/project-planner/references/template.md`, and that is the copy the validator reads.

## Install

### Claude Code — plugin

```bash
git clone <this-repo> ~/project-planner
claude --plugin-dir ~/project-planner     # try it for one session
```

Once the repo is published, install it as a marketplace plugin instead:

```text
/plugin marketplace add <owner>/<repo>
/plugin install project-planner@project-planner
```

### Claude Code — plain skill

```bash
mkdir -p ~/.claude/skills
cp -r skills/project-planner ~/.claude/skills/
```

Claude picks it up on the next session. Ask "plan this project" or use the description's trigger phrases.

### Claude apps (claude.ai, desktop)

```bash
cd skills && zip -r project-planner.zip project-planner
```

Upload the zip under **Settings → Capabilities → Skills**. Requires code execution to be enabled, because the skill runs two Python scripts.

### Gemini CLI — extension

```bash
gemini extensions link /path/to/project-planner     # local, live-reloads
gemini extensions install https://github.com/<owner>/<repo>   # from git
```

Gives you `/plan <idea>`, the `project-planner` agent skill, and `GEMINI.md` context. Verified with `gemini extensions validate .` and `gemini extensions list`.

### Gemini CLI — skill only

```bash
gemini skills link skills/project-planner --scope user
```

### Kimi Code CLI

```bash
mkdir -p ~/.config/agents/skills
cp -r skills/project-planner ~/.config/agents/skills/
```

Kimi also reads `~/.kimi/skills/`, `~/.claude/skills/`, `~/.codex/skills/` and project-level `.agents/skills/`. Invoke with `/skill:project-planner`, or just ask it to plan a project.

### Cursor

```bash
mkdir -p .agents/skills .cursor/rules
cp -r /path/to/project-planner/skills/project-planner .agents/skills/
cp /path/to/project-planner/integrations/.cursor/rules/plan-project.mdc .cursor/rules/
```

### Codex, OpenHands, and other AGENTS.md agents

```bash
mkdir -p .agents/skills
cp -r /path/to/project-planner/skills/project-planner .agents/skills/
cat /path/to/project-planner/integrations/AGENTS.md.snippet >> AGENTS.md
```

Any agent that reads `AGENTS.md` and can read files will follow the pointer.

### Anywhere else

The skill is just Markdown plus two stdlib-only Python scripts. Copy `skills/project-planner/` wherever your agent looks for skills, or paste `SKILL.md` into the system prompt and keep the `references/` and `scripts/` directories reachable.

## Use

```text
/plan a shift-swapping app for a 40-person café group
```

```text
Plan this build before we write any code. I want a v1 in six weeks.
```

The agent reconnoitres the repo, then asks in rounds of at most five questions, each with a default. Reply "defaults" at any point to accept the rest. Four rounds is the ceiling.

Three modes:

- **Interview** (default) — asks, then writes.
- **Autopilot** — no questions. Say "don't ask me anything, just plan it" or run non-interactively. Every gap becomes a labelled assumption, and the plan stays `draft`.
- **Update** — a plan already exists. Say "update the plan: we're dropping SMS". Only affected sections change, the version bumps, and the change log records it.

At the end the agent reports what is decided, what is assumed, what is still open, and the next three tasks.

## Verify

```bash
python3 skills/project-planner/scripts/validate_plan.py --dir docs/planning --strict
```

Exit code 0 means the plan meets the contract. Anything else prints file and line for each finding:

```text
FAIL  docs/planning  —  2 error(s), 1 warning(s)
  ERROR   PLAN.md:64  REQ-002 has no AC-### acceptance criterion
  ERROR   PLAN.md:201 acceptance criteria not owned by any task: AC-006
  WARNING risks.md:7  RISK-001 score 5 does not equal 2x3
```

## Example

`examples/shift-swap/docs/planning/` is a complete, approved plan set that passes `--strict` with zero findings. Read it when you need the target level of detail: a real problem statement, six acceptance criteria, three ADRs, four risks, three assumptions, and 16 traceable tasks across four milestones.

## Repo layout

```text
.
├── skills/project-planner/
│   ├── SKILL.md                          # workflow, modes, non-negotiables
│   ├── references/                       # interview bank, contract, gates, template, examples
│   ├── assets/plan/                      # the fill-in doc set
│   └── scripts/                          # scaffold_plan.py, validate_plan.py
├── .claude-plugin/                       # plugin.json + marketplace.json
├── commands/                             # plan.md (Claude), plan.toml (Gemini)
├── gemini-extension.json + GEMINI.md     # Gemini CLI extension
├── integrations/                         # AGENTS.md snippet, Cursor rule
├── examples/shift-swap/                  # validated worked example
├── tests/                                # 25 tests over both scripts
└── Software Project Planning Template.md # original source template
```

## Design notes

**One `PLAN.md`, not seven files.** Splitting the plan by section guarantees drift. The registers are separate because they are append-only logs, not prose.

**IDs and a validator, not good intentions.** `REQ → AC → T` traceability is the difference between a plan and a mood board. The validator makes the chain mechanical, so an agent cannot hand you a task list that silently drops a requirement.

**Unknowns are first-class.** Every gap becomes a numbered question or assumption with a default. That is what lets a plan be complete on day one and still honest.

**The repo outranks the interview.** Stack, deploy target and data shape are read from the code before anyone is asked. Users should not be quizzed about facts their own repository answers.

**No dependencies.** The scripts use only the Python standard library, so they run wherever an agent can run `python3`. `plan.json` is JSON rather than YAML for the same reason.

**No secrets, ever.** The validator rejects private-key blocks and common token formats, and the contract forbids secret values anywhere in the doc set — environment variable names only.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

25 tests cover scaffolding (metadata, tokens, idempotence, `--force`, `--dry-run`) and validation (traceability, duplicate IDs, placeholders, secrets, approval rules, `plan.json` consistency).

## License

MIT. See `LICENSE`.
