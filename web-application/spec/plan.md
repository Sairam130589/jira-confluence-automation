# Implementation Plan: Jira Delivery Insights Web Application

**Status:** Draft  
**Date:** 2027-01-01  
**Planning basis:** [constitution.md](./constitution.md), [specification.md](./specification.md), and the decisions and provisional MVP assumptions in [clarify.md](./clarify.md).

## Delivery Approach

Build one internal web application with two independently verifiable capabilities: a Jira sprint dashboard and an on-demand stakeholder report generator. Use the constitution's React 18/Vite, Node.js/Express, and PostgreSQL 18 stack.

The planned request path is:

`React client -> Express API -> Jira Data Center as the signed-in user`

PostgreSQL stores application configuration, role/identity mappings, and minimal audit metadata only. Jira issue data, uploaded workbooks, and generated PowerPoint files are transient. Jira access is read-only, and there is no Confluence, Forge gadget, CLI, scheduled report, or automatic Jira polling in this release.

This is a milestone-based plan rather than a calendar schedule. Effort and dates should be estimated after Phase 0 validates the Jira deployment and authentication path.

## Phases and Milestones

### Phase 0 - Confirm the implementation baseline

**Goal:** Convert the current draft plus user clarifications into an implementation-ready baseline and validate the external Jira dependencies.

**Work:**

- Update `specification.md` to reflect the confirmed transient report-download model, optional history-dependent dashboard metrics, and workbook upload workflow.
- Adopt or explicitly revise the provisional assumptions in `clarify.md` for authentication, roles, configuration ownership, query scope, persistence, RAG, workbook validation, and non-functional targets.
- Confirm the deployed Jira Data Center version, per-user authentication mechanism, required Story Points field ID, board access, and available issue/history APIs.
- Confirm whether the Jira identity can be propagated per user without a shared account. If the assumed PAT flow is unsupported, select an approved alternative before implementing authentication.
- Review the proposed RAG and workbook validation defaults with the Delivery Manager; record any changes in the specification.
- Turn the confirmed acceptance criteria into a prioritized test matrix for both capabilities.

**Milestone M0 - Baseline approved**

- The specification and assumptions do not contradict one another.
- Per-user Jira access is technically feasible on the target Jira Data Center deployment.
- Required board, JQL, Story Points, and history capabilities are documented, including which optional metrics may be omitted.
- The initial roles, workbook contract, report lifecycle, and RAG rules are approved for MVP.

**Exit gate:** Do not begin integration implementation until per-user Jira authentication and the effective issue scopes have a viable, approved design.

### Phase 1 - Establish the application foundation

**Goal:** Create a runnable client, API, and database foundation with consistent quality checks.

**Work:**

- Initialize the React 18/Vite client and Node.js/Express server using repository-standard tooling and lockfiles.
- Define client/server configuration, API error conventions, request validation, structured logging, and health/readiness checks.
- Run PostgreSQL 18 through the existing Docker Compose setup; add versioned schema migrations and verify startup/readiness behavior.
- Set up environment-specific configuration and placeholder-only examples; ensure local credentials are not committed.
- Add the smallest useful unit, API, and client test harnesses plus lint/build commands.
- Verify the application can start locally with the database and that database/API failures are reported explicitly.

**Milestone M1 - Local application skeleton runs**

- Client and API start independently and communicate through the documented API boundary.
- PostgreSQL 18 starts and passes its health check; migrations run repeatably.
- Health checks, lint, tests, and production builds pass.
- No real credentials or user data are required for the smoke test.

### Phase 2 - Implement identity, roles, and configuration

**Goal:** Ensure every Jira request and application action is authorized for the individual user.

**Work:**

- Integrate the approved organization SSO for application login.
- Implement per-user Jira Data Center authentication using the mechanism approved in Phase 0; use a per-user PAT only if supported.
- Keep Jira credentials server-side, encrypted, session-bound, and out of PostgreSQL, client bundles, logs, and generated content; clear them on logout/session expiry.
- Implement role checks: authenticated users may view permitted dashboard data; only Delivery Manager/report-generator users may upload workbooks and generate reports; application administrators manage shared configuration.
- Add administrator-managed Jira base URL, project key, and report JQL settings, plus board selection limited to boards the signed-in user can access.
- Restrict configured Jira hosts to approved HTTPS origins and protect session-changing requests against CSRF.
- Ensure user-owned request data and responses cannot be read by another user.

**Milestone M2 - Identity and isolation verified**

- Successful and denied Jira access paths preserve the individual user's Jira permissions.
- No shared Jira account is used.
- Role-restricted report actions and administrator-only configuration are enforced by the API, not only hidden in the UI.
- Session expiry, logout, and credential failures produce explicit, safe responses.
- Cross-user authorization tests show no credential, workbook, or response leakage.

### Phase 3 - Build the Jira Data Center integration layer

**Goal:** Provide a single, tested server-side boundary for all Jira reads.

**Work:**

- Implement a typed Jira client/service for project, board, sprint, issue, and supported history/report requests.
- Apply the Phase 0 query rules consistently:
  - Dashboard: selected board filter, selected sprint, configured project, and Story/Bug issue types.
  - Report: selected board filter, report JQL, configured project, and Story/Bug issue types.
- Configure and validate the Story Points field ID; represent missing estimates separately from zero.
- Implement pagination, bounded concurrency, a 30-second request timeout, and retries only for transient read-only requests. Honor Jira rate-limit guidance.
- Normalize authorization, validation, unavailable-history, empty-result, rate-limit, and service errors without disguising partial results as complete.
- Do not cache Jira responses across users. Do not implement Jira write operations.
- Use Jira history for completion dates and sprint membership changes when available; make history-dependent dashboard metrics optional as confirmed.

**Milestone M3 - Jira service contract verified**

- Fixture tests verify board/project/JQL/type intersections and per-user visibility.
- Pagination and error paths are tested, including a failed page in a multi-page result.
- Story Points, status category, and completion dates map to normalized domain data.
- When sprint history is unavailable, the integration reports that capability as unavailable so the UI can omit the metrics without using fabricated values.

### Phase 4 - Deliver the sprint dashboard

**Goal:** Implement the dashboard's core progress metrics and interactions.

**Work:**

- Add API operations to list permitted boards and sprints and retrieve a selected sprint's data.
- Build the responsive dashboard with board/sprint selectors, sprint goal, status counts, completed/remaining points, and unestimated issue indicators.
- Default to the sole active sprint. If there is no sole active sprint, prompt the user to choose; show clear no-board/no-sprint/no-issue states.
- Add links/drill-downs to relevant Jira issues.
- Add manual refresh and a last-successful-refresh timestamp. Do not poll Jira automatically.
- Show burndown and added/removed-work metrics only when authoritative history is available; otherwise show a concise unavailable state and continue rendering the dashboard.
- Ensure refresh failures are explicit and never present stale or partial results as fresh success.

**Milestone M4 - Sprint dashboard accepted**

- Dashboard values reconcile with the signed-in user's Jira-visible selected sprint.
- Null estimates remain in issue counts but not point totals; zero is a valid estimate.
- Done-category issues count as completed; other in-scope issues count as remaining.
- History-dependent metrics are omitted when unavailable without blocking the rest of the dashboard.
- Manual refresh works, no background polling occurs, and empty/error states are verified.

### Phase 5 - Deliver workbook and stakeholder-report generation

**Goal:** Let an authorized Delivery Manager create and download a validated PowerPoint report.

**Work:**

- Generate the downloadable `.xlsx` template with the six specified sheets and headers.
- Implement upload validation for the approved workbook schema, provisional 10 MB limit, required sheets/headers/row fields, enumerations, and date cells.
- Ignore fully blank rows; report malformed rows with sheet/row/field details; reject invalid required data; never silently drop malformed content.
- Reject unsupported macro-enabled workbooks and unsafe formulas/external content. Process workbook contents transiently and discard them after success or failure.
- Implement report-date and window calculations in `Asia/Kolkata`: the most recent Monday, `[D - 14 days, D)`, and `[D, D + 14 days)`.
- Assemble Jira issue counts/completion history and workbook content using the approved source-precedence rules; do not infer unsupported dates or measures.
- Implement milestone and overall RAG using the approved rules. Missing evidence must result in **Unknown / not assessed**, not Green.
- Generate the source-defined stakeholder deck sections, omit empty optional sections, include Jira traceability links where practical, and split overflowing content rather than silently truncating it.
- Return the `.pptx` as a transient download using a project/date filename. Do not persist the workbook, generated deck, or Jira payload and do not distribute the report automatically.
- Ensure failures during validation, Jira access, report assembly, generation, or download are explicit and leave no transient files behind.

**Milestone M5 - Report workflow accepted**

- The template is downloadable and conforms to the approved schema.
- Valid uploads generate a `.pptx`; invalid workbooks block generation with actionable row-level errors.
- Monday/non-Monday date fixtures verify the exact report date and both half-open reporting windows.
- RAG boundary fixtures cover on-plan, 14-day slip, more-than-14-day slip, active blockers, and insufficient evidence.
- The deck contains all applicable required sections, preserves source traceability, and is available only to the requesting user.
- Repeated generation creates a new transient download; no report or workbook is retained by the application.

### Phase 6 - End-to-end hardening and release readiness

**Goal:** Verify the integrated application against the constitution, user scenarios, and provisional MVP quality targets.

**Work:**

- Run end-to-end tests for both features using authorized and denied Jira identities and representative Jira/workbook fixtures.
- Verify the report date, issue scope, points, status counts, RAG, error handling, and download contents against known expected results.
- Test the provisional performance targets: p95 dashboard response under 5 seconds and report generation under 30 seconds for up to 500 scoped issues; record results against the target Jira deployment.
- Check WCAG 2.1 AA behavior, keyboard use, accessible names, contrast, responsive layout, loading/empty/error states, and downloadable file behavior.
- Review HTTPS/session/CSRF protections, host allowlisting, workbook parser safety, cross-user isolation, secret handling, audit data minimization, and PostgreSQL failure behavior.
- Verify cleanup of transient workbooks and generated files on success, error, timeout, and client disconnect.
- Run the full relevant test, lint, and build commands; document deployment configuration and operational recovery steps.

**Milestone M6 - Release candidate approved**

- All accepted scenarios have reproducible tests and pass.
- Performance and accessibility checks meet the approved targets or have documented, approved exceptions.
- Security and data-isolation checks pass; no secrets or unnecessary user/Jira data are retained.
- The Docker-backed PostgreSQL 18 application starts from a clean environment and migrations/health checks succeed.
- Outstanding clarification assumptions are either approved or recorded as explicit release limitations.

## Cross-Phase Definition of Done

- Work maps to an approved requirement or an explicitly accepted planning assumption.
- The React client, Express API, and PostgreSQL responsibilities remain separated as required by the constitution.
- Relevant tests cover successful behavior and important authorization, validation, integration, and persistence failures.
- User-facing states distinguish loading, empty, unavailable, denied, and failed data.
- No Jira write operations, scheduled work, automatic polling, Confluence behavior, Forge gadget, or shared-account fallback is introduced.
- Logs and errors contain no credentials or unauthorized Jira content.

## Dependencies and Risks

| Dependency or risk | Plan |
| --- | --- |
| Jira Data Center authentication may not support the assumed per-user PAT flow. | Validate in Phase 0; do not build a shared-account workaround. Select an approved per-user alternative or block integration. |
| Jira history/report endpoints or permissions may not expose burndown and membership changes. | Confirm during Phase 0/3; omit those dashboard metrics when unavailable, as approved. |
| RAG assumptions may not match stakeholder policy. | Review the date thresholds and conservative blocker handling before Phase 0 closes; surface insufficient evidence as Unknown. |
| Jira configuration scope may need to expand beyond one instance/project. | Start with one admin-configured instance/project; treat multi-instance support as a separate approved scope change. |
| Network latency or large issue histories may miss provisional response targets. | Measure against the real Jira deployment in Phase 6; tune pagination/concurrency within the user's permissions and report incomplete results explicitly. |
| The original specification has unresolved statements that conflict with confirmed clarifications. | Reconcile FR-011, FR-012, FR-027, retention, and workbook-size requirements in `specification.md` during Phase 0 before implementation. |

## Out of Scope for This Plan

- Confluence integration or automation.
- Jira Cloud or Atlassian Forge deployment.
- Jira issue/sprint mutation, report scheduling, background polling, or automatic report distribution.
- Persistent storage of uploaded workbooks, Jira issue payloads, or generated PowerPoint decks.
- Historical report-date selection or reconstruction of unsupported historical snapshots.
