# Implementation Tasks: Jira Delivery Insights Web Application

**Status:** Draft  
**Planning basis:** [plan.md](./plan.md), [specification.md](./specification.md), and the decisions and assumptions in [clarify.md](./clarify.md).

Tasks are grouped by delivery phase and ordered by dependencies. Tasks marked **Parallel** may proceed independently once their dependencies are met. Each task is complete only when its acceptance criteria pass and the result is documented. Phase 0 is a release-planning gate; do not start Jira integration work until its authentication and scope decisions are viable.

## Phase 0 - Confirm the implementation baseline

### T001 - Reconcile the specification with confirmed decisions

**Depends on:** None

- Update `specification.md` to state that reports are transient downloads and not retained.
- Replace FR-027's server-side overwrite requirement with the transient-download behavior.
- Update FR-011/FR-012 so history-dependent dashboard metrics may be omitted when Jira history is unavailable.
- Clarify Excel template download and workbook upload; remove Forge gadget and local CLI/file-system delivery assumptions.
- Align report retention, workbook size, and scope statements with approved clarification decisions.

**Acceptance criteria:**

- The specification, plan, and clarification file agree on C-01 through C-03.
- No requirement implies server-side report retention or Forge/CLI delivery.
- Jira Data Center and per-user identity remain the integration scope.

### T002 - Verify Jira Data Center capabilities and per-user access

**Depends on:** None

- Record the target Jira Data Center version and the approved per-user authentication mechanism.
- Confirm board discovery/access, Story Points field ID, sprint APIs, issue pagination, and completion-history access.
- Determine whether burndown and sprint-membership history are available; record unavailable capabilities as optional.
- Verify the actual identity used by representative Jira requests.

**Acceptance criteria:**

- A test request succeeds as an individual authorized user and is denied for a user without permission.
- No shared-account fallback is needed or proposed.
- Supported endpoints, field mappings, and known limitations are recorded for implementation.

### T003 - Approve application roles, configuration ownership, and query scope

**Depends on:** T001

- Confirm the provisional roles: authenticated dashboard viewer, report generator/Delivery Manager, and application administrator.
- Confirm one Jira Data Center instance and one configured project for MVP.
- Approve admin-managed base URL/project/report JQL and user-selected permitted board behavior.
- Approve separate issue scopes: dashboard board filter + sprint + project + Stories/Bugs; report board filter + report JQL + project + Stories/Bugs.

**Acceptance criteria:**

- Each role has an explicit allow/deny action list.
- Each capability has a written effective issue-set definition.
- Invalid JQL, inaccessible boards, and out-of-scope issue types have defined outcomes.

### T004 - Approve workbook schema, RAG rules, and provisional quality targets

**Depends on:** T001

- Review required workbook sheets, row fields, accepted file format, and provisional 10 MB limit.
- Review the provisional RAG rules, including calendar-day thresholds, missing-data behavior, and blocker treatment.
- Confirm provisional performance targets, browser support, and WCAG 2.1 AA target, or record approved replacements.
- Confirm how report sections reconcile workbook narratives with Jira facts.

**Acceptance criteria:**

- The approved workbook schema identifies required/optional fields and blocking versus warning validation.
- RAG can be calculated deterministically from approved inputs; insufficient evidence yields Unknown.
- Provisional targets are approved or replaced with explicit values.

### T005 - Approve the MVP baseline and acceptance matrix

**Depends on:** T002, T003, T004

- Map each user story and functional requirement to one or more acceptance tests.
- Prioritize the two MVP capabilities and their shared authentication/configuration dependencies.
- Record test fixtures for Jira visibility, sprint calculations, report dates, RAG, workbook validation, and failure paths.

**Acceptance criteria:**

- The Phase 0 milestone M0 is signed off by the product owner and relevant Jira/application owners.
- All P0 assumptions required for implementation have an approved value or an explicit implementation gate.
- The test matrix covers authorized and denied users, empty data, unavailable history, and malformed input.

**Milestone M0 - Baseline approved**

Exit only when T001-T005 are complete and per-user Jira authentication plus effective query scope are feasible.

## Phase 1 - Establish the application foundation

### T006 - Scaffold the React 18/Vite client

**Depends on:** T005  
**Parallel:** Yes

- Set up the client in the existing `client` area with the repository's package manager and lockfile.
- Add development and production build commands and a minimal application shell.

**Acceptance criteria:**

- The client starts locally and produces a production build.
- No Jira credentials or server-only configuration are present in the client bundle.

### T007 - Scaffold the Node.js/Express API

**Depends on:** T005  
**Parallel:** Yes

- Set up the server in the existing `server` area.
- Define API routing, request validation, safe error responses, structured logging, and health/readiness endpoints.

**Acceptance criteria:**

- The server starts locally and responds to health/readiness checks.
- Invalid requests return the documented error shape and do not expose stack traces or secrets.

### T008 - Configure PostgreSQL 18 and schema migrations

**Depends on:** T005  
**Parallel:** Yes

- Use the Docker Compose PostgreSQL 18 service for local development.
- Add a versioned migration mechanism for configuration, role/identity mapping, and minimal audit metadata.
- Keep Jira credentials, issue payloads, uploaded workbooks, and generated decks out of persistent tables.

**Acceptance criteria:**

- PostgreSQL 18 passes its health check and the server can connect to it.
- Migrations apply successfully to a clean database and are repeatable.
- Database unavailability produces an explicit service error.

### T009 - Add developer quality and local smoke checks

**Depends on:** T006, T007, T008

- Add focused client/server test commands and lint/build scripts using the selected project tooling.
- Add a local smoke procedure that starts the client, API, and database without real Jira credentials or user data.

**Acceptance criteria:**

- A clean checkout can run the documented smoke procedure.
- Unit/API test, lint, and build commands pass.
- Health checks identify unavailable dependencies without returning success-shaped status.

**Milestone M1 - Local application skeleton runs**

Exit when T006-T009 pass from a clean local setup.

## Phase 2 - Implement identity, roles, and configuration

### T010 - Integrate application SSO

**Depends on:** T007, T008, T005

- Integrate the organization's approved SSO for application login.
- Create and validate the server-side user session and logout/expiry behavior.

**Acceptance criteria:**

- Valid users can sign in and sign out.
- Expired or invalid sessions cannot access protected API operations.
- Session cookies meet the approved secure, HttpOnly, and SameSite settings.

### T011 - Bind Jira credentials to the individual user

**Depends on:** T010, T002

- Implement the per-user Jira Data Center authentication mechanism approved in Phase 0.
- If PAT is supported, accept/use a per-user PAT for the active server-side session; otherwise use the approved alternative.
- Never place Jira credentials in browser storage, client bundles, PostgreSQL, logs, or report output.

**Acceptance criteria:**

- Jira requests are made as the signed-in user's Jira identity.
- Credentials are encrypted in server-side session handling and cleared on logout/expiry.
- Credential failure is explicit; no shared Jira account is used as a fallback.

### T012 - Enforce application roles and per-user data isolation

**Depends on:** T010, T011, T008

- Implement server-side role checks for dashboard access, report generation, and administrator configuration.
- Scope uploads, report-generation requests, and responses to the requesting user.

**Acceptance criteria:**

- Dashboard/report/configuration permissions match the approved role matrix.
- Unauthorized API calls fail even when invoked without the UI.
- Tests prove one user cannot read another user's credential, upload, or response data.

### T013 - Add administrator-managed Jira configuration

**Depends on:** T012, T008

- Persist the approved single-instance Jira base URL, project key, and report JQL.
- Provide permitted-board selection without elevating Jira permissions.
- Restrict Jira destinations to administrator-approved HTTPS origins.

**Acceptance criteria:**

- Only administrators can change shared Jira configuration.
- Invalid URL/project/JQL values are rejected with actionable errors.
- Board selection only returns boards accessible to the current Jira user.
- Arbitrary or non-HTTPS outbound Jira hosts are rejected.

### T014 - Complete session, CSRF, and security-event handling

**Depends on:** T010, T011, T012, T013

- Add CSRF protection to session-changing operations and security-relevant audit events.
- Ensure logs contain no credentials, workbook content, or unauthorized Jira data.

**Acceptance criteria:**

- Cross-site session-changing requests are rejected.
- Audit events contain only approved minimal metadata.
- Tests cover logout, session expiry, permission denial, and sensitive-data redaction.

**Milestone M2 - Identity and isolation verified**

Exit when T010-T014 pass as the individual Jira user and the approved application roles.

## Phase 3 - Build the Jira Data Center integration layer

### T015 - Implement the server-side Jira client

**Depends on:** T011, T002, T007

- Add server-side operations for projects, permitted boards, sprints, issues, and supported history/report endpoints.
- Keep Jira API calls behind a typed service boundary.

**Acceptance criteria:**

- Jira access is server-side and uses the request user's credential.
- No Jira write operation is exposed.
- Unit tests cover successful responses and normalized Jira authorization/service errors.

### T016 - Implement board and report query scoping

**Depends on:** T013, T015, T003

- Apply the approved dashboard and report issue-set intersections.
- Validate report JQL and enforce project and Stories/Bugs restrictions.

**Acceptance criteria:**

- Dashboard queries use selected board, sprint, project, and Story/Bug restrictions without report JQL.
- Report queries additionally apply configured report JQL.
- Out-of-scope issues are excluded; invalid JQL or board scope returns a clear error.

### T017 - Add pagination, timeout, retry, and partial-failure behavior

**Depends on:** T015

- Paginate all result sets, bound concurrency, apply the approved timeout, and honor Jira rate-limit guidance.
- Retry only transient read-only requests and report incomplete results when a required page fails.

**Acceptance criteria:**

- Tests cover multiple pages, rate-limit responses, timeouts, transient retries, and permanent failures.
- A failed required page cannot be presented as a complete success.
- Jira responses are not cached across users.

### T018 - Normalize Jira issues and sprint metrics inputs

**Depends on:** T016, T017

- Normalize issue key, summary, type, status/status category, estimate, and relevant dates.
- Map the configured Story Points field and distinguish null estimates from numeric zero.

**Acceptance criteria:**

- Stories and Bugs are included; other issue types are excluded.
- Null estimates are flagged as unestimated; zero is retained as a valid estimate.
- Done-category and non-Done issues are correctly represented for aggregation.

### T019 - Implement optional Jira history capabilities

**Depends on:** T015, T017, T002

- Retrieve completion history and supported sprint burndown/membership history.
- Represent unsupported or unauthorized history as unavailable, not as an empty history.

**Acceptance criteria:**

- Completion dates are exposed only when Jira history establishes them.
- Burndown and added/removed-work data are independently marked available or unavailable.
- Missing history does not fabricate values or fail unrelated dashboard metrics.

**Milestone M3 - Jira service contract verified**

Exit when T015-T019 pass fixtures for access control, scope, pagination, issue values, and optional history.

## Phase 4 - Deliver the sprint dashboard

### T020 - Add dashboard board and sprint API operations

**Depends on:** T018, T019, T012

- Expose permitted boards, their sprints, and selected-sprint data through authenticated API routes.

**Acceptance criteria:**

- Routes enforce user authentication and Jira visibility.
- Active, past, and future sprints can be retrieved without substituting one sprint for another.
- Empty, inaccessible, and failed Jira responses are distinguishable.

### T021 - Calculate sprint summaries

**Depends on:** T018, T020

- Calculate status counts, completed/remaining estimates, and unestimated counts.
- Include only currently in-sprint Stories/Bugs for current sprint totals; expose history-based changes separately.

**Acceptance criteria:**

- Counts include issues with null estimates.
- Point totals exclude null estimates and split by Done category versus other statuses.
- Zero and fractional estimates are calculated without rounding away valid values.

### T022 - Build dashboard navigation and selection UI

**Depends on:** T006, T020

- Add the dashboard page, board selector, sprint selector, and active-sprint default behavior.
- Add empty states for no permitted boards, no available sprints, and no issues.

**Acceptance criteria:**

- A sole active sprint is selected by default.
- When no sole active sprint exists, the user is prompted to select a permitted sprint.
- Selection changes load the selected board/sprint, not stale data from the prior selection.

### T023 - Render metrics, optional history, and Jira drill-downs

**Depends on:** T021, T022

- Render sprint goal, status counts, point totals, and unestimated indicators.
- Render history-based metrics only when available and add issue links/drill-downs.

**Acceptance criteria:**

- Metric values match the API response and their Jira issue set.
- Unavailable history is visibly labeled and omitted metrics do not appear as zero.
- Issue links point to the configured Jira instance and only expose permitted issues.

### T024 - Implement refresh and dashboard loading/error states

**Depends on:** T022, T023

- Refresh data on dashboard open and on explicit user action.
- Show the last successful refresh time and loading, empty, denied, unavailable, and failure states.

**Acceptance criteria:**

- No automatic polling or scheduled Jira requests occur.
- Manual refresh requests fresh data and updates the timestamp only on success.
- A refresh failure is explicit and does not present stale data as fresh success.

### T025 - Verify dashboard acceptance scenarios

**Depends on:** T020, T021, T022, T023, T024

- Add client/API tests for sprint selection, calculations, optional history, drill-down, and access failures.

**Acceptance criteria:**

- Tests cover active/past/future sprint selection, no/multiple active sprints, and empty issues.
- Tests cover unestimated, zero-point, Done, non-Done, and inaccessible issues.
- Tests verify manual refresh and prove no polling occurs.

**Milestone M4 - Sprint dashboard accepted**

Exit when T020-T025 pass and the dashboard reconciles against Jira-visible fixture data.

## Phase 5 - Deliver workbook and stakeholder-report generation

### T026 - Generate the downloadable workbook template

**Depends on:** T005, T007

- Create an `.xlsx` template with the six approved sheets and specified headers.
- Include concise instructions for allowed values and required fields.

**Acceptance criteria:**

- The template contains all required sheets and headers in the approved schema.
- Users can download and open it as `.xlsx`.
- Empty optional sections are represented without requiring fabricated example content.

### T027 - Implement transient workbook upload and validation

**Depends on:** T026, T012, T007

- Accept `.xlsx` uploads within the approved size limit and parse them without executing formulas/macros or external links.
- Validate sheets, headers, required row fields, dates, enumerations, and blank/partial rows.
- Keep workbook data private to the requesting user and discard it after the request completes or fails.

**Acceptance criteria:**

- Valid workbooks produce normalized input data.
- Missing sheets/headers and invalid rows produce sheet/row/field-specific errors.
- Fully blank rows are ignored; malformed non-empty rows are not silently dropped.
- Unsupported file types, oversized files, and unsafe workbook content are rejected.
- No workbook content is persisted after completion or failure.

### T028 - Implement report date and window calculation

**Depends on:** T005, T007

- Calculate the most recent Monday in `Asia/Kolkata` and both half-open 14-day windows.

**Acceptance criteria:**

- Monday runs use the current local day; non-Monday runs use the preceding Monday.
- Accomplishments use `[D - 14 days, D)` and plans use `[D, D + 14 days)`.
- Tests verify boundary dates and timezone conversion.

### T029 - Assemble report data from Jira and workbook

**Depends on:** T016, T018, T019, T027, T028

- Build report data using the approved source-precedence and deduplication rules.
- Include supported Jira issue counts/completion data and workbook narratives.

**Acceptance criteria:**

- Jira fields remain authoritative for issue keys, summaries, statuses, and history.
- Workbook remains authoritative for stakeholder-entered project narratives and planning data.
- Duplicate Jira-linked accomplishments are not repeated; discrepancies are surfaced for review.
- Unsupported completion dates, story points, capacity, and budget are not invented or included.

### T030 - Implement deterministic milestone and project RAG

**Depends on:** T004, T027, T029

- Implement the approved date thresholds, attention/blocker interpretation, precedence, and Unknown behavior.

**Acceptance criteria:**

- On-plan, 14-calendar-day slip, and greater-than-14-day slip cases produce the approved RAG.
- Active blocker and stakeholder-attention cases follow the approved precedence.
- Missing required evidence and no milestone evidence produce Unknown / not assessed, never inferred Green.
- Unit tests cover each rule and boundary.

### T031 - Generate the PowerPoint report

**Depends on:** T029, T030

- Generate the required stakeholder sections in the approved order and omit empty optional sections.
- Include Jira traceability links where practical and handle overflowing content without silent truncation.

**Acceptance criteria:**

- A valid report is a readable `.pptx` containing all applicable required sections.
- Date ranges, RAG, issue counts, and workbook-supplied content match normalized report data.
- Empty sections are omitted or explicitly marked empty; no unsupported content is fabricated.

### T032 - Deliver transient report download and cleanup

**Depends on:** T031, T012, T014

- Return the generated `.pptx` to the requesting authorized user with a project/date filename.
- Clean up temporary workbook/report data on success, error, timeout, and client disconnect.

**Acceptance criteria:**

- Only the requesting authorized user can receive the report.
- Each generation returns a new download and no report/workbook is retained server-side.
- Failure paths return explicit errors and leave no transient files or sensitive logs.

### T033 - Verify report and workbook acceptance scenarios

**Depends on:** T026, T027, T028, T029, T030, T031, T032

- Add tests for template generation, workbook validation, date calculation, source reconciliation, RAG, and download behavior.

**Acceptance criteria:**

- Tests cover valid/invalid workbook structure and row-level errors.
- Tests cover Monday/non-Monday date windows and RAG boundaries/missing evidence.
- Tests verify generated deck sections, traceability, transient handling, and authorized/denied access.

**Milestone M5 - Report workflow accepted**

Exit when T026-T033 pass and generated reports match approved fixture data.

## Phase 6 - End-to-end hardening and release readiness

### T034 - Run integrated end-to-end scenarios

**Depends on:** T025, T033

- Exercise the dashboard and report flows with authorized and denied users, valid/invalid workbooks, and Jira failures.

**Acceptance criteria:**

- All accepted user scenarios pass in a clean environment.
- Cross-user access, unavailable history, partial Jira failures, and empty results behave as specified.
- End-to-end tests confirm no polling, no Jira writes, and no report distribution.

### T035 - Verify performance and accessibility targets

**Depends on:** T034

- Measure the provisional 500-issue performance targets against the target Jira environment.
- Verify WCAG 2.1 AA and responsive behavior for supported browsers and screen widths.

**Acceptance criteria:**

- Dashboard p95 is under 5 seconds and report generation is under 30 seconds for up to 500 scoped issues, or an approved exception is documented.
- Keyboard navigation, accessible names, contrast, and error/loading states pass the agreed accessibility checks.

### T036 - Complete security and data-lifecycle verification

**Depends on:** T014, T027, T032, T034

- Verify authentication/session protections, outbound host restrictions, workbook safety, role checks, logging, and cleanup.
- Verify only approved PostgreSQL configuration/audit data is persisted and audit metadata follows the approved retention.

**Acceptance criteria:**

- Security tests confirm no shared credentials, cross-user access, secret leakage, unsafe outbound host, or unsafe workbook execution.
- Jira issue payloads, workbook content, and generated decks are absent from persistent storage and logs.
- PostgreSQL failures and authorization denials fail explicitly without exposing protected data.

### T037 - Prepare deployment and release sign-off

**Depends on:** T009, T034, T035, T036

- Document local Docker startup, environment configuration, migrations, health checks, deployment settings, and recovery steps.
- Run the full relevant test, lint, and production build commands from a clean setup.
- Record any approved MVP limitations or unresolved assumptions.

**Acceptance criteria:**

- A clean environment can start the client, API, and PostgreSQL 18 service using documented steps.
- Migrations, health checks, tests, lint, and production builds pass.
- Product, Jira, and security owners approve milestone M6 or document explicit release exceptions.

**Milestone M6 - Release candidate approved**

Exit when T034-T037 pass and no unresolved assumption creates an unapproved security or data-integrity risk.

## Milestone Summary

| Milestone | Completion condition |
| --- | --- |
| M0 - Baseline approved | Specification, Jira capability, per-user auth, query scope, RAG, and workbook assumptions are approved. |
| M1 - Local application skeleton runs | React client, Express API, PostgreSQL 18, migrations, and quality checks run locally. |
| M2 - Identity and isolation verified | SSO, per-user Jira identity, roles, configuration, and cross-user protections pass. |
| M3 - Jira service contract verified | Scoped, paginated, normalized Jira reads and optional history capabilities pass tests. |
| M4 - Sprint dashboard accepted | Dashboard data, manual refresh, selection, optional metrics, and error states pass acceptance tests. |
| M5 - Report workflow accepted | Workbook upload, report calculations, RAG, PowerPoint generation, transient download, and cleanup pass. |
| M6 - Release candidate approved | End-to-end, performance, accessibility, security, deployment, and release checks pass. |
