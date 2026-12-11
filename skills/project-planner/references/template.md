<!-- Canonical section structure. Fill-in scaffold: ../assets/plan/PLAN.md. The validator matches the headings below verbatim. -->

# Project Plan: [Project Name]

> **Status:** Draft | In Review | Approved  
> **Owner:** [Your Name / Team]  
> **Target v1 Date:** [YYYY-MM-DD]  
> **Last Updated:** [YYYY-MM-DD]

---

## 1. Problem & Target User

### Problem Statement
*Write a single, tool-agnostic sentence describing the pain point and who experiences it.*
> [Target user] struggles to [accomplish goal] because [root cause/friction], which leads to [negative outcome].

### Target Users & Roles
| Role | Description | Primary Goal |
| :--- | :--- | :--- |
| **[e.g., Standard User]** | [Who they are] | [What they want to achieve] |
| **[e.g., Admin]** | [Who they are] | [What they manage or oversee] |

### Success Metrics (v1)
How will you know the first release actually solved the problem?
* **Metric 1:** [e.g., User can complete core workflow in under 2 minutes]
* **Metric 2:** [e.g., Zero critical data-loss bugs during pilot testing]

### Constraints & Assumptions
* **Platform / Environment:** [e.g., Mobile-first web app, iOS/Android, CLI, desktop]
* **Connectivity:** [e.g., Must work offline and sync later / Requires constant internet]
* **Budget & Timeline:** [e.g., $0/month free-tier hosting, 4-week solo build]
* **Key Assumptions:** [e.g., Users already have a Google account for login]

---

## 2. Scope & MVP Boundaries

### Feature Prioritization
* **Must-Have (v1 MVP):** Features required for the product to be usable and deliver core value.
  * [ ] [Feature 1]
  * [ ] [Feature 2]
* **Nice-to-Have (v1.1+):** Valuable improvements deferred until after v1 ships.
  * [ ] [Feature 3]
  * [ ] [Feature 4]
* **Out of Scope:** Explicitly excluded to prevent scope creep.
  * [Excluded feature or integration]

### v1 Acceptance Criteria
*Define "done" for each Must-Have feature.*
* **[Feature 1]:**
  * Given [initial state], when [user action], then [expected outcome].
  * Error handling: When [invalid input/failure], the system displays [error behavior].
* **[Feature 2]:**
  * Given [initial state], when [user action], then [expected outcome].

---

## 3. User Flows & Interface Structure

### Core User Flows
* **Happy Path (Primary Workflow):**
  1. User lands on `[Screen/Entry Point]`
  2. User performs `[Action]`
  3. System validates and displays `[Result/Confirmation]`
* **Edge & Failure Paths:**
  * **Empty State:** [What appears when the user has no data yet?]
  * **Auth / Permission Failure:** [Where are unauthorized users redirected?]
  * **Network / API Error:** [How does the UI recover or retry?]

### Screen / Command Map
*List every distinct screen, route, or CLI command needed for v1.*
* `/` — [Landing / Dashboard]
* `/login` — [Authentication]
* `/items/:id` — [Detail / Edit view]
* `/settings` — [User preferences]

*(Optional: Link to wireframes, Figma file, or ASCII layout sketches here)*

---

## 4. Data Model & State

### Core Entities & Schema
| Entity | Field | Type | Constraints / Validation | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **User** | `id` | UUID | Primary Key | Auto-generated |
| | `email` | String | Unique, Required, Valid email | Used for login |
| | `created_at` | Timestamp | Required | UTC |
| **[Entity]** | `id` | UUID | Primary Key | |
| | `user_id` | UUID | Foreign Key -> `User.id` | Owner of record |
| | `[field_name]` | [Type] | [Required / Min-Max / Enum] | [Description] |

### Relationships & Access Rules
* **Relationships:** [e.g., One `User` has many `Projects`; one `Project` has many `Tasks`.]
* **Ownership & Permissions:** [e.g., Users can only read/write records where `user_id == current_user.id`.]

### State, Caching & Sensitive Data
* **Client vs. Server State:** [What lives in local storage/memory vs. the primary database?]
* **Offline / Sync Strategy:** [e.g., Last-write-wins, queue mutations offline, or online-only]
* **Sensitive Data & PII:** [List fields requiring encryption, hashing, or redaction from logs]

---

## 5. Architecture & Tech Stack

### System Pattern
* **Architecture Type:** [e.g., Monolithic full-stack app / SPA + REST API / Serverless / Local-first]
* **High-Level Data Flow:**
  ```text
  [Client UI] <---> [API / Auth Layer] <---> [Database / Storage]
                           |
                           +---> [3rd-Party Services]
  ```

### Tech Stack Decisions
| Layer | Choice | Why This Choice? |
| :--- | :--- | :--- |
| **Frontend** | [e.g., React / Flutter / Plain HTML+JS] | [Familiarity, performance, ecosystem] |
| **Backend / API** | [e.g., Node.js / Python / BaaS] | [Speed of development, hosting fit] |
| **Database** | [e.g., PostgreSQL / SQLite / Firestore] | [Relational needs, free tier, offline support] |
| **Auth** | [e.g., OAuth / JWT / Managed Auth] | [Security, minimal custom auth code] |
| **Hosting / CI** | [e.g., Vercel / Fly.io / GitHub Actions] | [Zero-config deploys, cost] |

### External Dependencies & Fallbacks
* **[Service Name, e.g., Stripe / OpenAI / Maps API]:**
  * **Purpose:** [What it does]
  * **Fallback if unavailable:** [e.g., Queue job for retry / Show friendly degraded message]

---

## 6. Security, Testing & Deployment

### Security Checklist
* [ ] All secrets and API keys stored in environment variables (never committed to Git).
* [ ] Server-side validation enforced on all user inputs (never trust client-only checks).
* [ ] Authorization checks verified on every protected route/query.
* [ ] Rate limiting and basic abuse protection configured on public endpoints.

### Testing Strategy
* **Unit Tests:** [Core business logic, data validators, utility functions]
* **Integration / E2E Tests:** [Critical happy-path flows, auth, database writes]
* **Manual QA Checklist:** [Target browsers, mobile screen sizes, slow-network throttling]

### Deployment & Operations
* **Environments:** `Local` -> `Staging/Preview` -> `Production`
* **Database Migrations:** [How schema changes are applied safely without losing data]
* **Monitoring & Logs:** [Where errors and uptime alerts will be tracked]
* **Rollback Plan:** [How to revert a broken deploy in under 5 minutes]

---

## 7. Milestones & Task Breakdown

### Milestone 1: Project Skeleton & Foundation
*Goal: Runnable app deployed to preview environment with database and auth wired up.*
* [ ] Initialize repository, linter, formatter, and environment config.
* [ ] Set up database schema and initial migration.
* [ ] Implement basic authentication flow.
* [ ] Deploy "Hello World" build to verify CI/CD pipeline.

### Milestone 2: Core End-to-End Flow
*Goal: Primary happy path works from UI to database and back.*
* [ ] Build API endpoints / data handlers for `[Core Entity]`.
* [ ] Build UI screens for `[Primary Workflow]`.
* [ ] Connect UI to backend and verify create/read/update/delete actions.

### Milestone 3: Edge Cases, Permissions & Error Handling
*Goal: App handles invalid input, empty states, and unauthorized access gracefully.*
* [ ] Enforce ownership/permission rules across all queries.
* [ ] Add empty states, loading indicators, and user-friendly error messages.
* [ ] Write automated tests for critical logic and happy paths.

### Milestone 4: Polish & v1 Release Prep
*Goal: Production-ready release.*
* [ ] Run manual QA across target devices/browsers.
* [ ] Verify backups, logging, and production environment variables.
* [ ] Tag `v1.0.0` and launch.