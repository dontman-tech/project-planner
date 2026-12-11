# Decision Log — Shift Swap

## DEC-001 — Postgres with a unique constraint instead of an application-level lock
- **Date:** 2026-11-24
- **Status:** accepted
- **Context:** Two staff can tap "Claim" within the same second. The pilot cannot tolerate a shift with two assignees, and the team has no distributed locking experience.
- **Decision:** Store `claimed_by` on `Shift` with a unique constraint and perform the claim in a single transaction that returns 409 on conflict.
- **Alternatives considered:** Redis lock — adds an operational dependency for one race; application-level `SELECT … FOR UPDATE` only — works, but the constraint also protects against future writers and manual fixes.
- **Consequences:** Double assignment becomes impossible at the storage layer; every new write path must handle 409.
- **Refs:** REQ-002, AC-003, RISK-001

## DEC-002 — Clerk email-link auth instead of passwords
- **Date:** 2026-11-24
- **Status:** accepted
- **Context:** Staff are on personal phones, work irregular hours, and already sign into payroll by email link. Password reset support would fall on two developers.
- **Decision:** Use Clerk with email-link sign-in only; roles and `site_id` are stored in our database and checked server-side.
- **Alternatives considered:** Custom JWT auth — four to six days of work plus reset flows; Google OAuth — not every staff member has a work Google account.
- **Consequences:** Sign-in depends on email delivery and on Clerk availability; sessions are short-lived and renew silently.
- **Refs:** REQ-001, section 5

## DEC-003 — Manager approval is required for every swap in v1
- **Date:** 2026-12-02
- **Status:** accepted
- **Context:** Managers are accountable for coverage and want a veto, but the stated goal is to remove them from routine coordination. Approval adds a step to every swap.
- **Decision:** Swaps reach `approved` only after a manager decision; the decision is one tap with an optional reason.
- **Alternatives considered:** Auto-approve swaps between trained staff — rejected for the pilot because coverage rules differ per site; approve only swaps inside 24 hours — deferred to v1.1 once rejection rates are known.
- **Consequences:** Median time to confirm depends on manager responsiveness; the success metric accounts for it, and the approval queue must be usable on a phone.
- **Refs:** REQ-003, AC-004, Metric 2
