---
project: "{{PROJECT}}"
slug: "{{SLUG}}"
status: draft
owner: "{{OWNER}}"
target_v1: "{{TARGET_V1}}"
last_updated: "{{DATE}}"
plan_version: 1
mode: "{{MODE}}"
---

# Project Plan: {{PROJECT}}

> **Status:** Draft
> **Owner:** {{OWNER}}
> **Target v1 Date:** {{TARGET_V1}}
> **Last Updated:** {{DATE}}

<!--
Fill every {{TOKEN}} and delete the guidance comments. No token, "TBD", or empty cell may survive:
the validator treats them as errors. Unknowns become Q-### in open-questions.md or ASM-### in
assumptions.md — never a blank. Keep IDs unique and never renumber.
-->

---

## 1. Problem & Target User

### Problem Statement
> {{PROBLEM_STATEMENT}}

<!-- Shape: [Target user] struggles to [goal] because [root cause], which leads to [negative outcome]. -->

### Target Users & Roles
| Role | Description | Primary Goal |
| :--- | :--- | :--- |
| **{{ROLE_1}}** | {{ROLE_1_DESCRIPTION}} | {{ROLE_1_GOAL}} |
| **{{ROLE_2}}** | {{ROLE_2_DESCRIPTION}} | {{ROLE_2_GOAL}} |

### Success Metrics (v1)
* **Metric 1:** {{SUCCESS_METRIC_1}}
* **Metric 2:** {{SUCCESS_METRIC_2}}

### Constraints & Assumptions
* **Platform / Environment:** {{PLATFORM}}
* **Connectivity:** {{CONNECTIVITY}}
* **Budget & Timeline:** {{BUDGET_TIMELINE}}
* **Key Assumptions:** {{KEY_ASSUMPTIONS}}

---

## 2. Scope & MVP Boundaries

### Feature Prioritization
* **Must-Have (v1 MVP):** Features required for the product to be usable and deliver core value.
  * [ ] `REQ-001` {{MUST_HAVE_1}}
  * [ ] `REQ-002` {{MUST_HAVE_2}}
* **Nice-to-Have (v1.1+):** Valuable improvements deferred until after v1 ships.
  * [ ] `REQ-003` {{NICE_TO_HAVE_1}}
* **Out of Scope:** Explicitly excluded to prevent scope creep.
  * {{OUT_OF_SCOPE}}

### v1 Acceptance Criteria
* **`REQ-001` {{MUST_HAVE_1}}:**
  * `AC-001` Given {{AC_001_GIVEN}}, when {{AC_001_WHEN}}, then {{AC_001_THEN}}.
  * Error handling: When {{AC_001_ERROR_CONDITION}}, the system {{AC_001_ERROR_BEHAVIOUR}}.
* **`REQ-002` {{MUST_HAVE_2}}:**
  * `AC-002` Given {{AC_002_GIVEN}}, when {{AC_002_WHEN}}, then {{AC_002_THEN}}.
  * Error handling: When {{AC_002_ERROR_CONDITION}}, the system {{AC_002_ERROR_BEHAVIOUR}}.

---

## 3. User Flows & Interface Structure

### Core User Flows
* **Happy Path (Primary Workflow):**
  1. User lands on `{{ENTRY_POINT}}`
  2. User performs `{{PRIMARY_ACTION}}`
  3. System validates and displays `{{PRIMARY_RESULT}}`
* **Edge & Failure Paths:**
  * **Empty State:** {{EMPTY_STATE}}
  * **Auth / Permission Failure:** {{AUTH_FAILURE_PATH}}
  * **Network / API Error:** {{NETWORK_ERROR_PATH}}

### Screen / Command Map
* `{{ROUTE_1}}` — {{ROUTE_1_PURPOSE}}
* `{{ROUTE_2}}` — {{ROUTE_2_PURPOSE}}
* `{{ROUTE_3}}` — {{ROUTE_3_PURPOSE}}

---

## 4. Data Model & State

### Core Entities & Schema
| Entity | Field | Type | Constraints / Validation | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **User** | `id` | UUID | Primary Key | Auto-generated |
| | `email` | String | Unique, Required, Valid email | Used for login |
| | `created_at` | Timestamp | Required | UTC |
| **{{ENTITY_1}}** | `id` | UUID | Primary Key | |
| | `user_id` | UUID | Foreign Key -> `User.id` | Owner of record |
| | `{{ENTITY_1_FIELD}}` | {{ENTITY_1_FIELD_TYPE}} | {{ENTITY_1_FIELD_CONSTRAINT}} | {{ENTITY_1_FIELD_NOTES}} |

### Relationships & Access Rules
* **Relationships:** {{RELATIONSHIPS}}
* **Ownership & Permissions:** {{OWNERSHIP_RULES}}

### State, Caching & Sensitive Data
* **Client vs. Server State:** {{STATE_SPLIT}}
* **Offline / Sync Strategy:** {{OFFLINE_STRATEGY}}
* **Sensitive Data & PII:** {{SENSITIVE_DATA}}

---

## 5. Architecture & Tech Stack

### System Pattern
* **Architecture Type:** {{ARCHITECTURE_TYPE}}
* **High-Level Data Flow:**
  ```text
  {{DATA_FLOW_DIAGRAM}}
  ```

### Tech Stack Decisions
| Layer | Choice | Why This Choice? |
| :--- | :--- | :--- |
| **Frontend** | {{STACK_FRONTEND}} | {{STACK_FRONTEND_WHY}} |
| **Backend / API** | {{STACK_BACKEND}} | {{STACK_BACKEND_WHY}} |
| **Database** | {{STACK_DATABASE}} | {{STACK_DATABASE_WHY}} |
| **Auth** | {{STACK_AUTH}} | {{STACK_AUTH_WHY}} |
| **Hosting / CI** | {{STACK_HOSTING}} | {{STACK_HOSTING_WHY}} |

### External Dependencies & Fallbacks
* **{{DEPENDENCY_1}}**
  * **Purpose:** {{DEPENDENCY_1_PURPOSE}}
  * **Fallback if unavailable:** {{DEPENDENCY_1_FALLBACK}}

---

## 6. Security, Testing & Deployment

### Security Checklist
* [ ] All secrets and API keys stored in environment variables (never committed to Git).
* [ ] Server-side validation enforced on all user inputs (never trust client-only checks).
* [ ] Authorization checks verified on every protected route/query.
* [ ] Rate limiting and basic abuse protection configured on public endpoints.

### Testing Strategy
* **Unit Tests:** {{UNIT_TESTS}}
* **Integration / E2E Tests:** {{E2E_TESTS}}
* **Manual QA Checklist:** {{MANUAL_QA}}

### Deployment & Operations
* **Environments:** `Local` -> `Staging/Preview` -> `Production`
* **Database Migrations:** {{MIGRATIONS}}
* **Monitoring & Logs:** {{MONITORING}}
* **Rollback Plan:** {{ROLLBACK}}

---

## 7. Milestones & Task Breakdown

### Milestone 1: Project Skeleton & Foundation
*Goal: {{M1_GOAL}}*
* [ ] **T1.1** {{M1_TASK_1}} `enabling`
* [ ] **T1.2** {{M1_TASK_2}} `enabling`
* [ ] **T1.3** {{M1_TASK_3}} `enabling`

### Milestone 2: Core End-to-End Flow
*Goal: {{M2_GOAL}}*
* [ ] **T2.1** {{M2_TASK_1}} `AC-001`
* [ ] **T2.2** {{M2_TASK_2}} `AC-002`

### Milestone 3: Edge Cases, Permissions & Error Handling
*Goal: {{M3_GOAL}}*
* [ ] **T3.1** {{M3_TASK_1}} `AC-001`
* [ ] **T3.2** {{M3_TASK_2}} `AC-002`

### Milestone 4: Polish & v1 Release Prep
*Goal: {{M4_GOAL}}*
* [ ] **T4.1** {{M4_TASK_1}} `enabling`
* [ ] **T4.2** {{M4_TASK_2}} `enabling`
