---
project: "Shift Swap"
slug: "shift-swap"
status: approved
owner: "Dana Ruiz"
target_v1: "2027-02-05"
last_updated: "2026-12-11"
plan_version: 3
mode: interview
---

# Project Plan: Shift Swap

> **Status:** Approved
> **Owner:** Dana Ruiz
> **Target v1 Date:** 2027-02-05
> **Last Updated:** 2026-12-11

---

## 1. Problem & Target User

### Problem Statement
> Café staff at a 40-person, three-site group struggle to swap shifts because trades happen in a group chat where nobody verifies coverage, which leads to understaffed shifts and managers discovering the change after the rota is published.

### Target Users & Roles
| Role | Description | Primary Goal |
| :--- | :--- | :--- |
| **Staff member** | Barista or kitchen staff on a published rota, 16–38 hours a week | Hand off a shift they cannot work and pick up one they can |
| **Site manager** | Runs one site, publishes the rota, accountable for coverage | Approve swaps without chasing the group chat |

### Success Metrics (v1)
* **Metric 1:** At least 80% of swaps in the first month are confirmed with no message to a manager outside the app.
* **Metric 2:** Median time from offer to confirmed swap is under 30 minutes.
* **Metric 3:** Zero shifts with two assignees during the four-week pilot.
* **Metric 4:** Zero cross-site permission incidents in the pilot.

### Constraints & Assumptions
* **Platform / Environment:** Mobile-first web app; staff use personal phones in the browser, no app install.
* **Connectivity:** Online only. A swap needs a server round-trip; offline use is not supported in v1.
* **Budget & Timeline:** Free-tier hosting and managed auth; six weeks, two developers, one part-time designer.
* **Key Assumptions:** Every staff member has a work email already used for payroll, so email can carry login and notifications.

---

## 2. Scope & MVP Boundaries

### Feature Prioritization
* **Must-Have (v1 MVP):** Features required for the product to be usable and deliver core value.
  * [ ] `REQ-001` A staff member can offer one of their published shifts to the open board.
  * [ ] `REQ-002` A staff member can claim an open shift from their own site.
  * [ ] `REQ-003` A site manager can approve or reject a claimed swap before the rota changes.
* **Nice-to-Have (v1.1+):** Valuable improvements deferred until after v1 ships.
  * [ ] `REQ-004` Weekly email digest of open shifts per site.
* **Out of Scope:** Explicitly excluded to prevent scope creep.
  * Payroll export, rota generation, shift-pattern templates, native mobile apps, cross-site swaps, and SMS notifications. Requests for these become v1.1 candidates; they do not enter the v1 backlog.

### v1 Acceptance Criteria
* **`REQ-001` Offer a shift:**
  * `AC-001` Given a staff member on `/shifts` with a shift starting more than 2 hours from now, when they tap "Offer to swap", then the shift appears on `/open` for their site within 1 second and is marked "Offered" in their own list.
  * Error handling: When the shift starts in 2 hours or less, the system hides the offer action and shows "Too late to swap — speak to your manager."
  * `AC-002` Given a shift already offered, when the same staff member opens it again, then the app shows "Already on the open board" and offers no second action.
* **`REQ-002` Claim an open shift:**
  * `AC-003` Given an open shift offered by another staff member at the same site, when a staff member taps "Claim", then the shift is assigned to them within 1 second, disappears from `/open`, and the offerer sees "Covered by Sam Okafor."
  * Error handling: When two staff claim the same shift at once, the second request returns 409 and the app shows "Taken by Sam Okafor" with the shift removed from the list.
* **`REQ-003` Manager approval:**
  * `AC-004` Given a claimed swap, when the site manager approves it, then the rota shows the new assignee within 1 second and both staff receive a confirmation email within 5 minutes.
  * Error handling: When the manager rejects the swap, both staff receive an email with the manager's reason and the shift returns to the original owner.
  * `AC-005` Given a staff member without the manager role, when they open `/admin/swaps`, then the app returns a 403 page and writes an authorization-denied event to the audit log.
  * `AC-006` Given an approved swap whose shift starts within 24 hours, when the manager approves it, then the app requires a confirmation step naming the 24-hour rule before the rota changes.

---

## 3. User Flows & Interface Structure

### Core User Flows
* **Happy Path (Primary Workflow):**
  1. User lands on `/` and sees their next three shifts
  2. User opens `/shifts`, taps "Offer to swap" on Saturday 14:00–22:00
  3. System moves the shift to `/open` and confirms with "Your shift is on the open board"
  4. Another staff member opens `/open`, taps "Claim", and the offerer is notified in-app
  5. The manager approves on `/admin/swaps`; the rota updates and both staff get email
* **Edge & Failure Paths:**
  * **Empty State:** `/open` with no offers shows "No open shifts at Riverside right now" plus a link back to `/shifts`.
  * **Auth / Permission Failure:** Unauthenticated users are redirected to `/login?next=<path>`; authenticated non-managers hitting `/admin/*` get the 403 page and an audit event.
  * **Network / API Error:** Mutations show an inline retry banner with the failed action preserved; a 409 on claim refreshes the list and names the new assignee.

### Screen / Command Map
* `/` — Dashboard: next three shifts, pending swap status
* `/login` — Email link sign-in
* `/shifts` — My published shifts with offer action
* `/open` — Open shifts at my site with claim action
* `/admin/swaps` — Manager queue: approve, reject with reason, audit trail

---

## 4. Data Model & State

### Core Entities & Schema
| Entity | Field | Type | Constraints / Validation | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **User** | `id` | UUID | Primary Key | Auto-generated |
| | `email` | String | Unique, Required, Valid email | Login identity, PII |
| | `display_name` | String | Required, 2–40 chars | Shown on swaps, PII |
| | `role` | Enum | Required: `staff` or `manager` | Authorization source |
| | `site_id` | UUID | Required, Foreign Key -> `Site.id` | Scopes the open board |
| | `created_at` | Timestamp | Required | UTC |
| **Shift** | `id` | UUID | Primary Key | |
| | `owner_id` | UUID | Required, Foreign Key -> `User.id` | Current assignee |
| | `site_id` | UUID | Required, Foreign Key -> `Site.id` | Copied from rota |
| | `starts_at` | Timestamp | Required, must be future on creation | UTC |
| | `ends_at` | Timestamp | Required, greater than `starts_at` | UTC |
| | `status` | Enum | Required: `published`, `offered`, `claimed`, `approved` | Single source of swap state |
| | `claimed_by` | UUID | Nullable, Foreign Key -> `User.id`, unique per shift | Set once, never overwritten |
| **SwapRequest** | `id` | UUID | Primary Key | |
| | `shift_id` | UUID | Required, Foreign Key -> `Shift.id` | One open request per shift |
| | `offered_by` | UUID | Required, Foreign Key -> `User.id` | Audit trail |
| | `claimed_by` | UUID | Nullable, Foreign Key -> `User.id` | |
| | `decided_by` | UUID | Nullable, Foreign Key -> `User.id` | Manager who approved or rejected |
| | `decision_note` | String | Nullable, max 280 chars | Rejection reason |
| | `status` | Enum | Required: `open`, `claimed`, `approved`, `rejected`, `withdrawn` | |
| | `created_at` | Timestamp | Required | UTC |
| **Site** | `id` | UUID | Primary Key | |
| | `name` | String | Unique, Required | Riverside, Old Town, Station |

### Relationships & Access Rules
* **Relationships:** One `Site` has many `User` and many `Shift`; one `User` has many `Shift` as owner; one `Shift` has at most one open `SwapRequest`; one `SwapRequest` has one `offered_by` and at most one `claimed_by`.
* **Ownership & Permissions:** Staff read only their own shifts and the open board for their `site_id`. Claiming requires a different `site_id` match and a different `owner_id`. Only users with `role = manager` and the matching `site_id` may approve or reject. Every query filters by `site_id` server-side; client filters are cosmetic.

### State, Caching & Sensitive Data
* **Client vs. Server State:** Postgres holds all swap state. The browser caches `/open` for 15 seconds via revalidation; there is no optimistic assignment because the claim result is authoritative.
* **Offline / Sync Strategy:** None. Writes require connectivity; a failed write surfaces a retry banner rather than queueing.
* **Sensitive Data & PII:** `User.email` and `User.display_name` are PII. TLS in transit, encrypted at rest by the database provider, email redacted from application logs, deleted within 30 days of a staff member leaving.

---

## 5. Architecture & Tech Stack

### System Pattern
* **Architecture Type:** Single-page frontend plus a JSON API in one deployable service and one Postgres instance. No queue, no cache tier.
* **High-Level Data Flow:**
  ```text
  [React SPA] <--HTTPS--> [FastAPI + Clerk JWT check] <--SQL--> [Postgres]
                                   |
                                   +--> [Clerk: identity]
                                   +--> [Postmark: email]
  ```

### Tech Stack Decisions
| Layer | Choice | Why This Choice? |
| :--- | :--- | :--- |
| **Frontend** | React 19 + Vite + TypeScript | Both developers ship React weekly; one bundle, no SSR needed because every screen is behind login |
| **Backend / API** | FastAPI on Python 3.12 | The swap state machine needs explicit validation; the team's payroll tooling is Python, so one language for scripts and service |
| **Database** | Postgres 16 (managed) | Claiming a shift needs a single-row transaction plus a unique constraint, which is what makes double assignment impossible; rota data is relational |
| **Auth** | Clerk, email-link only | Removes password reset and session work; email link matches how staff already sign into payroll |
| **Hosting / CI** | Fly.io + GitHub Actions | Two-region deploy with health checks in one config file; free allowance covers pilot traffic |

### External Dependencies & Fallbacks
* **Clerk (identity)**
  * **Purpose:** Sign-in, session tokens, user invitations.
  * **Fallback if unavailable:** Existing sessions keep working for their token lifetime; sign-in shows "Sign-in is temporarily unavailable" and the manager uses the rota CSV until it recovers.
* **Postmark (transactional email)**
  * **Purpose:** Sign-in links and swap decision emails.
  * **Fallback if unavailable:** Emails queue for 30 minutes with exponential retry; in-app status remains authoritative and the manager sees "email pending" on `/admin/swaps`.

---

## 6. Security, Testing & Deployment

### Security Checklist
* [x] All secrets and API keys stored in environment variables (never committed to Git).
* [x] Server-side validation enforced on all user inputs (never trust client-only checks).
* [x] Authorization checks verified on every protected route/query.
* [x] Rate limiting and basic abuse protection configured on public endpoints.
* [x] Site-scoped queries verified with a cross-site test user in the E2E suite.

### Testing Strategy
* **Unit Tests:** Swap state machine transitions, the 2-hour offer cutoff, the 24-hour confirmation rule, `site_id` scoping helpers, email payload builders.
* **Integration / E2E Tests:** Offer → claim → approve happy path; double-claim returns 409; non-manager gets 403 on `/admin/swaps`; rejected swap returns the shift to the original owner.
* **Manual QA Checklist:** iPhone SE and Pixel 7 on Chrome and Safari, 3G throttling on claim, screen-reader pass on `/open`, expired session mid-claim.

### Deployment & Operations
* **Environments:** `Local` -> `Staging/Preview` -> `Production`
* **Database Migrations:** Alembic with expand/contract: add nullable column, backfill, switch reads, drop later. Every migration runs in a transaction and is reversible in one step.
* **Monitoring & Logs:** Sentry for exceptions, Fly health checks on `/healthz`, Postmark delivery failures surfaced on `/admin/swaps`; the owner is on-call during the pilot.
* **Rollback Plan:** `fly releases rollback` returns the previous image in under 2 minutes; migrations stay backwards compatible for one release, so a rollback never needs a down-migration.

---

## 7. Milestones & Task Breakdown

### Milestone 1: Project Skeleton & Foundation
*Goal: A deployed "hello world" with the schema, sign-in, and CI green.*
* [x] **T1.1** Initialise the repo with TypeScript, ESLint, Prettier, and `.env.example` listing `DATABASE_URL`, `CLERK_SECRET_KEY`, `POSTMARK_TOKEN`. `enabling`
* [x] **T1.2** Create the `Site`, `User`, `Shift`, `SwapRequest` schema and the first Alembic migration. `enabling`
* [x] **T1.3** Wire Clerk email-link sign-in and a protected `/me` endpoint returning role and `site_id`. `enabling`
* [x] **T1.4** Deploy to Fly.io with a GitHub Actions pipeline running lint and tests on every push. `enabling`

### Milestone 2: Core End-to-End Flow
*Goal: One staff member offers a shift and another claims it, from UI to database and back.*
* [ ] **T2.1** Implement `POST /shifts/{id}/offer` with the 2-hour cutoff and status transition. `AC-001`
* [ ] **T2.2** Build `/shifts` and `/open` with the offer action and open-board list. `AC-001`
* [ ] **T2.3** Implement `POST /swaps/{id}/claim` inside a transaction that sets `claimed_by` once. `AC-003`
* [ ] **T2.4** Build the claim action and the "Covered by …" confirmation state. `AC-003`

### Milestone 3: Edge Cases, Permissions & Error Handling
*Goal: Invalid input, races, and unauthorized access are handled without silent data loss.*
* [ ] **T3.1** Return 409 on concurrent claims and refresh the list with the winning assignee's name. `AC-003`
* [ ] **T3.2** Implement manager approve and reject with reason, notifying both staff by email. `AC-004`
* [ ] **T3.3** Enforce manager-only access on `/admin/swaps` and write authorization-denied audit events. `AC-005`
* [ ] **T3.4** Add empty states, loading skeletons, the already-offered message, and the retry banner for failed writes. `AC-002`
* [ ] **T3.5** Add the 24-hour confirmation step and cover it with an E2E test. `AC-006`

### Milestone 4: Polish & v1 Release Prep
*Goal: Pilot-ready release with backups, alerts, and a rehearsed rollback.*
* [ ] **T4.1** Run manual QA on iPhone SE and Pixel 7 under 3G throttling; log and fix blockers. `enabling`
* [ ] **T4.2** Verify nightly backups restore into staging, and that alert routing reaches the owner's phone. `enabling`
* [ ] **T4.3** Tag `v1.0.0`, publish the manager one-pager, and rehearse the rollback. `enabling`
