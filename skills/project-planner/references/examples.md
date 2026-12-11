# Examples

The full worked example is `examples/shift-swap/docs/planning/` in this repository: a complete plan set that passes `validate_plan.py --strict`. Read it when you need the target level of detail — it is deliberately short, and every line carries a decision.

Below are the patterns worth copying, and the ones worth avoiding.

## Acceptance criterion

Weak — cannot fail, cannot be tested:

> **Profile:** Users can manage their profile.

Strong — one path plus one failure path, both observable:

> **AC-004 (REQ-002):** Given a signed-in staff member on `/profile`, when they save a display name of 2–40 characters, then the header updates within 1 second and the name persists after reload.
> Error handling: when the name is empty or longer than 40 characters, the field shows "Name must be 2–40 characters" and the save button stays disabled.

## Stack rationale

Weak — restates the choice:

> | **Database** | PostgreSQL | It is a good database |

Strong — states the constraint it satisfies:

> | **Database** | PostgreSQL | Swaps need multi-row transactions (accept a request, release the two shifts atomically); the team already operates Postgres, so no new ops surface |

## Risk entry

Weak:

> | RISK-001 | Bugs | High | High | Be careful |

Strong:

> | RISK-001 | Two staff accept the same open shift during a race | medium | high | 6 | Enforce a unique constraint on `shift.accepted_by` and return 409 on conflict | Two 409s reported in a week, or any shift with two assignees in the audit log | Dana |

## Assumption entry

Weak:

> | ASM-001 | Users have email | Maybe |

Strong:

> | ASM-001 | All staff have a work email on file in the HR export | Owner's description of onboarding; not verified against the export | Check the export for blank emails before M1 ships | Auth fails for those staff; needs a manager-invite fallback |

## Open question entry

Weak:

> | Q-001 | What about notifications? | | | | |

Strong:

> | Q-001 | Do swap requests need SMS, or is email enough? | Cost per message and provider choice depend on it | REQ-004 (notifications), M3 | Dana | 2026-01-15 | Email only; SMS added post-v1 | open |

## Milestone goal

Weak — a task group, not a delivery:

> ### Milestone 2: Backend work
> - [ ] Build endpoints

Strong — a shippable state:

> ### Milestone 2: Core End-to-End Flow
> *Goal: A staff member can post an open shift and another can claim it, from UI to database and back, on the preview environment.*

## Scope exclusion

Weak:

> * Out of scope: nothing

Strong:

> * Out of scope: payroll export, shift-pattern templates, mobile apps, manager approval workflows. Requests for these become v1.1 candidates; they do not enter the v1 backlog.

The last one matters: an explicit exclusion is what protects the deadline when the first "small addition" arrives.
