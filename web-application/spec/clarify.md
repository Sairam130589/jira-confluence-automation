# Specification Review: Clarifications

## Review Scope

Reviewed [constitution.md](./constitution.md) and [specification.md](./specification.md), including the referenced Jira sprint-dashboard and stakeholder-report requirements.

The following decisions are confirmed for this review:

- Both source documents contribute functional scope to the web application.
- Jira Data Center and individual user authentication are the target integration model.
- React 18/Vite, Node.js/Express, and PostgreSQL 18 via Docker are the target stack.
- Confluence workflows are excluded until separately specified.
- Reports are generated transiently and downloaded; they are not retained by the application.
- If Jira history is unavailable, the burndown and sprint-change metrics may be omitted.
- Users download the Excel template and upload the completed workbook; no Forge gadget is required.

**Review outcome:** The user has resolved C-01 through C-03. The P0 decisions and functional/data gaps below now include planning assumptions for a web-app MVP. These assumptions enable design and estimation but should be confirmed before production release, especially where they affect identity, authorization, retention, or report correctness.

## Contradictions and Scope Conflicts

### C-01 - Report delivery and retention (Resolved by user)

**References:** FR-026, FR-027, FR-035; Open Questions 4 and 5.

**Decision:** Reports are generated transiently and downloaded. The application does not retain generated reports, and it cannot overwrite a browser-local file. This resolves server-side report retention and overwrite concerns.

**Planning assumption:** Each generation is a new download with the same project/date-based filename; the browser or user handles local filename collisions. FR-027 is not applicable to transient output and should be removed or rewritten in `specification.md`.

### C-02 - History-based dashboard metrics (Resolved by user)

**References:** FR-011 and FR-012; SC-001 through SC-003.

**Decision:** If the required Jira history is unavailable, it is acceptable to skip both the burndown and added/removed-work metrics. Their absence does not block the dashboard.

**Planning assumption:** Omit the affected chart/list and show a concise “History unavailable” note so omission is not mistaken for zero activity. Do not fabricate a trend or change count. Update FR-011 and FR-012 in `specification.md` to match this behavior.

### C-03 - Web-app workbook and dashboard delivery (Resolved by user)

**References:** Summary; FR-026, FR-028, FR-029; Assumptions.

**Decision:** Users download the Excel template and upload a completed workbook in the web application. No Atlassian Forge gadget is required; the dashboard is part of the web application.

**Planning assumption:** The report is generated in response to the user's request and returned as a `.pptx` download. Local CLI execution and writing to the server/project root are out of scope.

## Blocking Decisions (Planning Assumptions Provided)

### B-01 - Application authentication and Jira credential flow (P0)

**References:** FR-001, FR-002; Open Question 1; Constitution, Core Principle II.

Individual Jira identity is required, but the application login mechanism and the secure delegation of that identity to Jira Data Center are undefined. The constitution requires credentials to remain on the server; FR-002 prohibits exposure but does not specify how credentials are acquired, stored, renewed, revoked, or associated with an application session.

**Clarify:**

- How do users authenticate to this application?
- Which Jira Data Center authentication mechanism is supported, and does it provide user-delegated API access?
- Are Jira credentials ever stored, and if so, where, for how long, and how are they protected and revoked?
- How are session expiry, logout, reauthentication, and failed authorization handled?

**Planning assumption:** Use the organization's existing SSO for application login. Each user supplies or authorizes their own Jira Data Center credential using a mechanism supported by the deployed instance; for an MVP, use a per-user PAT if supported. Keep it server-side, encrypted, session-bound, and out of PostgreSQL; clear it on logout/session expiry. Never fall back to a shared Jira account. Confirm the supported Jira mechanism before implementation.

### B-02 - User roles and access to application features and data (P0)

**References:** User Stories 1-4; FR-001, FR-035; Key Entities.

The specification names team members, Scrum Masters, managers, and a Delivery Manager but does not define whether these are distinct application roles, which users may generate reports or change configuration, or whether one user's workbook/report is visible to another. Jira permissions alone do not define authorization for application functions or data stored by this application.

**Clarify:** Define the application roles and allowed actions, report/workbook ownership and sharing, and whether all signed-in users can use both capabilities.

**Planning assumption:** All authenticated users may view the dashboard subject to their Jira permissions. Only users assigned the Delivery Manager/report-generator role may upload workbooks and generate reports. Workbooks and generated response data are private to the requesting user; no sharing feature is included. An application administrator manages roles and shared connection configuration.

### B-03 - Configuration ownership and isolation (P0)

**References:** FR-003, FR-004; Open Question 2; Key Entities.

The base URL, project, board, and JQL are configurable, but the specification does not say who can set them or whether they are global, per-user, or per-project. In a multi-user application, this affects both query scope and data isolation.

**Clarify:** Define the configuration owner, scope, validation, change permissions, and behavior when users have access to different projects or boards. Confirm whether multiple Jira Data Center instances are supported.

**Planning assumption:** The MVP supports one Jira Data Center instance and one configured project (`SAMPLE_PROJECT`). An administrator configures the base URL, project, and default report JQL. Users may select among boards they are individually permitted to access; the selected board is request-scoped and is not used to grant access.

### B-04 - Issue-selection semantics (P0)

**References:** FR-003, FR-004, FR-007, FR-020.

The specification combines a board's saved filter, a configurable JQL, a project key, and a Stories/Bugs restriction but does not define their exact relationship. It is unclear whether all predicates are intersected, whether JQL is used only for reports or also for the dashboard, and what happens when a board filter or JQL excludes otherwise eligible sprint issues.

**Clarify:** Define the effective issue set for each capability, predicate precedence, and behavior for invalid JQL, unsupported clauses, excluded issue types, and issues outside the selected project.

**Planning assumption:** The dashboard uses the intersection of the selected board's saved filter, selected sprint membership, project, and Story/Bug issue types; it does not apply the report JQL. The report uses the intersection of the selected board filter, configured report JQL, configured project, and Story/Bug issue types. Invalid JQL or board configuration blocks that request with a clear error; no issue outside the intersection is included.

### B-05 - Jira Data Center history and field support (P0)

**References:** FR-009, FR-011, FR-012, FR-020, FR-021; Open Question 3.

The target Jira deployment/version is not identified. The specification requires story-point estimates, sprint membership changes, completion history, and daily burndown values but does not identify supported Jira Data Center versions, the story-points field mapping, or the data source/API contract for those histories.

**Clarify:** Identify the Jira Data Center version(s), confirm the Story Points field ID/configuration, and verify which history/report endpoints are available to the signed-in user. Decide whether missing history is an accepted degraded state or a deployment blocker.

**Planning assumption:** Target the organization's deployed Jira Data Center version and use its supported Agile and issue-history APIs. Configure the Story Points field ID rather than relying on a display-name guess. When history cannot be retrieved, omit burndown and added/removed-work metrics as confirmed in C-02; when completion dates cannot be established, do not claim date-specific accomplishments.

### B-06 - Persistence and data lifecycle (P0)

**References:** Constitution, Technology Standards and Core Principles III-IV; FR-035; Open Question 5.

The constitution requires PostgreSQL for durable relational data, but the specification does not state what the database stores. Possible data include user/configuration mappings, uploaded workbooks, Jira-derived results, generated reports, refresh history, and audit events. The retention question is unresolved, so data ownership, isolation, deletion, and recovery cannot yet be defined.

**Clarify:** Identify persistent entities and their purpose, retention/deletion rules, per-user or per-project ownership, backup/recovery expectations, and whether uploads or reports are stored at all.

**Planning assumption:** PostgreSQL stores only application configuration, role/identity mappings, and minimal audit metadata needed to operate the service. Do not persist Jira issue payloads, uploaded workbooks, or generated decks. Process workbook content transiently and discard it after the report response is completed or fails. Store no Jira credentials in PostgreSQL. Retain minimal audit metadata for 90 days, then delete it; confirm this provisional retention period with the organization.

### B-07 - RAG rules are not deterministic enough to implement (P0)

**References:** FR-023, FR-024, FR-030, FR-032; Open Question 5.

Terms that drive RAG are undefined: “on plan,” “key milestone,” “major target,” “material issue,” “critical blocker,” and “critical path.” The input workbook has free-form `Status` and `Commentary` fields but no explicit criticality, key-milestone, actual-completion-date, or target-missed fields. The specification also does not say whether “two weeks” means calendar or working days or define when evidence is insufficient.

**Clarify:**

- Define the date/status inputs and calculations for each milestone's RAG, including missing baseline/forecast dates and completed or cancelled milestones.
- Define criticality, materiality, critical-path, and major-target indicators and their source.
- Define the 14-day boundary and priority when conditions overlap.
- Define when milestone and overall RAG must be **Unknown / not assessed**, including when there are no milestone rows.

**Planning assumption:** Calculate slip using calendar days between baseline and forecast dates: forecast on/before baseline is on plan; 1-14 days late is Amber; more than 14 days late is Red. Until the workbook has a key-milestone field, treat all milestones as key. Treat a risk/issue marked `Stakeholder Attention=Yes` as material (at least Amber), and an active row in `Blockers and Asks` as a project-level blocker (Red); Red takes precedence. A milestone without the dates/status needed to assess it, or a report with no milestone evidence, is Unknown rather than Green. Confirm these conservative defaults and add explicit criticality/actual-date fields if the business requires finer RAG distinctions.

## Functional and Data Gaps (Planning Assumptions Provided)

### G-01 - Dashboard calculation rules and historical-sprint meaning (P1)

**References:** FR-006 through FR-010; SC-001 and SC-002.

The specification does not define:

- Whether a past sprint is displayed using current issue status/estimates or the state at sprint completion.
- Whether “remaining” includes all non-Done issues regardless of resolution, cancellation, removal, or reopened status.
- How zero, negative, fractional, changed, or invalid story-point values are treated.
- Whether issue counts are current counts or include issues added/removed from the sprint.
- How re-added issues and multiple add/remove events are counted, or the time zone/cutoff used for “after the sprint began.”
- Which project-specific field is the Jira Story Points field when multiple candidate fields exist.

**Clarify:** Specify metric formulas, as-of date semantics, field mapping, and treatment of non-standard statuses and repeated scope changes.

**Planning assumption:** Show current Jira values at dashboard refresh time, including for past sprints; do not imply an end-of-sprint snapshot. Count currently in-sprint Stories/Bugs by their current status. A null estimate is unestimated; zero is a valid estimate; accept non-negative numeric values including decimals and flag invalid/negative values. Count Done-category estimates as completed and all other in-scope estimates as remaining. Show additions/removals as distinct Jira issue keys based on membership history after the sprint start; the same key may appear in both lists if it was removed and later re-added.

### G-02 - Sprint-selection and empty-state behavior (P1)

**References:** User Story 1; FR-006, FR-014, FR-015.

No behavior is defined for boards with no active sprint, multiple active sprints, no past/future sprints, empty sprints, inaccessible boards, deleted sprints, or a user with no permitted boards. The dashboard also lacks a defined “last refreshed” indicator and cache-consistency expectation.

**Clarify:** Define the initial and empty states, sprint ordering/date display, error states, and whether refresh results need a visible timestamp or freshness guarantee.

**Planning assumption:** Select the sole active sprint by default. If none or more than one is active, require the user to choose from permitted sprints; show a clear empty state when there are no permitted sprints or no issues. Show the last successful refresh time. A refresh failure preserves no success-shaped data and displays an actionable error.

### G-03 - Report source reconciliation and provenance (P1)

**References:** FR-019 through FR-025; workbook sheets in FR-028.

The report combines Jira and workbook data but does not define precedence or deduplication when both contain the same accomplishment, plan, issue, or status. It is unclear which Jira fields populate report summaries, how workbook entries linked by Jira key are reconciled with Jira, or how conflicts are shown. The report's issue-count denominator and treatment of issues completed, created, or changed at the reporting-window boundary are also unclear.

**Clarify:** Define data provenance for each report section, Jira/workbook precedence and deduplication, issue inclusion and date-boundary rules, and how users can trace report content back to its source.

**Planning assumption:** Jira is authoritative for issue keys, summaries, status, estimates, and completion history; the workbook is authoritative for stakeholder-entered milestones, outcomes, plans, risks, blockers, and decisions. Use a related Jira key for traceability and deduplicate Jira-derived accomplishments by key. If workbook narrative conflicts with Jira status/history, preserve the workbook narrative but do not override Jira facts; flag material discrepancies for the Delivery Manager to review.

### G-04 - Workbook validation contract is incomplete (P1)

**References:** FR-028 through FR-032; User Story 3.

The six sheets and headers are listed, but the specification does not define:

- Which columns and row values are required versus optional (beyond `Type` and `Stakeholder Attention`).
- Allowed values for `Status`, date formats/time zones, or how formulas, blank rows, duplicate rows, merged cells, and unsupported workbook features are handled.
- Whether unknown extra sheets/columns are accepted, ignored, or rejected.
- What constitutes an invalid value that blocks generation versus a warning.
- Whether all six sheets must exist even when their sections are empty.

**Clarify:** Define a workbook schema and validation policy for each sheet, including accepted file size/format, required fields, enumerations, duplicates, formulas, and warnings versus blocking errors.

**Planning assumption:** Require all six named sheets and listed headers, even if a section has no rows. Accept `.xlsx` only; use a provisional 10 MB upload limit. Ignore fully blank rows, reject partially populated rows missing required values, reject formulas/macros in consumed cells, and report unknown columns as warnings rather than silently importing them. Require a milestone name; accomplishment description; plan description and target date; risk/issue type, description, and status; blocker text and status; and decision text and status. Keep optional cells blankable. Treat `Risk`/`Issue` and `Yes`/`No` as case-insensitive enumerations. Treat other status cells as display text, with only an agreed set of resolved/closed values considered inactive; the exact status vocabulary must be confirmed before RAG is finalized.

### G-05 - Report presentation and output behavior (P1)

**References:** FR-025 through FR-027; User Story 2.

“Concise,” “stakeholder-oriented,” and “readable” are subjective. The spec does not define slide count/order, issue-link behavior, chart requirements, handling of long text or large issue volumes, visual accessibility criteria, preview behavior, or what a successful download looks like. The filename's required components are stated, but the exact pattern and duplicate behavior are unresolved.

**Clarify:** Define the expected deck outline and layout constraints, data truncation/overflow behavior, traceability links, accessibility expectations, preview/download UX, and duplicate filename/report behavior.

**Planning assumption:** Generate the report on the server and return a `.pptx` download; do not provide an in-app editor or automatic distribution. Keep the source-defined section order, omit empty optional sections, include Jira links for Jira-derived issue content where practical, and split overflowing content across slides instead of silently truncating it. Use a project/date filename; repeated requests produce new transient downloads and do not create server-side duplicates.

### G-06 - Report history and backdated reporting (P1)

**References:** FR-016 through FR-018; FR-026; `project_spec.md`, Sections 2-3.

The source specification says historical reports are limited to the most recent Monday, but the web-app requirements do not explicitly state whether users may choose a different report date or regenerate prior periods. It is also unclear whether Jira history is queried as of the report date or current state is combined with historical event dates.

**Clarify:** Confirm whether report-date selection is prohibited, and define which Jira data is evaluated as of the report date versus the generation time.

**Planning assumption:** Do not offer report-date selection in the MVP; always use the most recent Monday in `Asia/Kolkata`. Generate from current Jira data at request time, using Jira history to determine whether completion occurred inside the specified lookback window. Do not reconstruct an unsupported historical snapshot.

## Quality, Security, and Operational Gaps (Planning Assumptions Provided)

### Q-01 - Measurable non-functional acceptance criteria are missing (P1)

**References:** SC-001 through SC-009; Constitution, Core Principle V.

Success criteria mostly describe correct behavior but provide no response-time, maximum issue/workbook volume, concurrency, availability, or error-recovery targets. “Responsive,” “accessible contrast,” and “actionable errors” have no measurable acceptance standard.

**Clarify:** Define expected load/latency and scale, supported browser/screen sizes, accessibility conformance target, and any availability or recovery expectations.

**Planning assumption:** For an initial internal MVP, target WCAG 2.1 AA, current desktop Chrome and Edge, and a responsive layout down to 360 CSS pixels. Provisionally target p95 dashboard response under 5 seconds and report generation under 30 seconds for up to 500 scoped issues, with a 10 MB workbook limit. Treat these as provisional service targets and validate them against the deployed Jira instance before release.

### Q-02 - Security and privacy controls need operational detail (P1)

**References:** FR-001, FR-002, FR-005, FR-035; Constitution, Core Principle II.

The spec prohibits credential leakage and cross-user data exposure but does not define transport security, session protections, CSRF/CORS policy, credential encryption, secret rotation, audit events, or protections against unsafe Jira URL configuration and malicious workbook content. The chosen per-user identity model must be preserved across asynchronous requests and downloads.

**Clarify:** Define the required security controls and threat boundaries for sessions, Jira credentials, configurable Jira hosts, workbook parsing, report downloads, audit logging, and cross-user isolation.

**Planning assumption:** Require HTTPS; use secure, HttpOnly, SameSite session cookies and CSRF protection; restrict configured Jira hosts to administrator-approved HTTPS origins; validate redirects and outbound destinations; and parse `.xlsx` without executing formulas, macros, or external links. Keep per-user Jira credentials server-side and session-bound. Log security-relevant events without credentials or issue payloads.

### Q-03 - PostgreSQL responsibilities and failure behavior are unspecified (P1)

**References:** Constitution, Technology Standards and Core Principles III-IV; Key Entities; FR-033 and FR-035.

The database is part of the required stack. B-06 proposes what to persist, but database-failure behavior and migration, backup, or recovery requirements are not specified.

**Clarify:** Tie each persistent entity to PostgreSQL or explicitly state that it is not persisted; define expected behavior for database outages and any migration/recovery requirements.

**Planning assumption:** Use versioned schema migrations. If PostgreSQL is unavailable, fail affected requests explicitly and do not return success-shaped or cross-user cached data. Back up the small persistent configuration/audit dataset using the deployment's standard protected backup process; do not back up transient workbooks or report files because they are not persisted.

### Q-04 - Jira API resilience and scale are unspecified (P1)

**References:** FR-003 through FR-005, FR-011 through FR-014, FR-020, FR-033.

The spec does not define pagination, request timeouts, rate-limit handling, retry rules, caching, partial failures, or limits for large boards and issue histories. These affect both dashboard freshness and report correctness.

**Clarify:** Define supported data volumes and how the application handles pagination, timeouts, rate limits, retries, and partial Jira failures without presenting incomplete results as complete.

**Planning assumption:** Paginate every Jira result set; bound concurrent requests; use a 30-second request timeout; honor Jira rate-limit/retry guidance; and retry only transient, read-only requests. Do not cache results across users. If any required page fails, mark the affected result incomplete and show an error rather than presenting partial data as complete.

### Q-05 - Error and empty states lack user-facing acceptance detail (P2)

**References:** User Story 4; FR-033 and FR-034; Constitution, Core Principle V.

The spec requires actionable errors and distinguishes unavailable data, zero, and empty results, but does not define the messages or recovery actions for invalid credentials, permission denial, no matching issues, unavailable history, malformed workbooks, database errors, and PowerPoint failures.

**Clarify:** Define the minimum information and recovery action for each error class, while preventing credential or unauthorized-data disclosure.

**Planning assumption:** Show a concise, actionable message, the affected operation, and a safe retry or configuration action where applicable. Distinguish empty results, unavailable data, authorization failures, and service errors; include a support correlation ID for unexpected failures. Never show credentials, stack traces, or unauthorized Jira content.

## Acceptance and Prioritization Gaps (Planning Assumptions Provided)

### A-01 - All user stories are marked P1 (P1)

**References:** User Stories 1-4.

The priorities do not distinguish the two major product capabilities from supporting workbook validation and error handling. This makes sequencing and a minimum release scope unclear.

**Clarify:** Rank the capabilities and identify which dashboard/report features are required for the first usable release versus follow-up work.

**Planning assumption:** Keep both the sprint dashboard and stakeholder report in the MVP, with individual authentication and authorization as prerequisites. Deliver shared integration/configuration and the dashboard before report generation; workbook validation is a prerequisite for the report. History-dependent dashboard metrics may be omitted when unavailable, as confirmed in C-02.

### A-02 - Several acceptance scenarios do not test the stated success criteria (P1)

**References:** User Story acceptance scenarios; SC-001 through SC-009.

The criteria do not specify assertions for multiple boards, missing active sprints, historical burndown, work added/removed, RAG boundary cases, no milestones, duplicate report generation, or workbook row-level error details. Several success criteria such as “reconciles” and “all applicable required sections” are not tied to a reproducible fixture or expected result.

**Clarify:** Add representative test cases and expected outputs for these boundary conditions, and define how correctness is measured for the dashboard totals, RAG, report dates, and workbook validation.

**Planning assumption:** Before release, add fixture-based acceptance coverage for: Monday and non-Monday report dates and both date windows; estimated, unestimated, zero-point, and Done/non-Done sprint issues; missing history; no/multiple active sprints; RAG at on-plan, 14-day, and greater-than-14-day boundaries plus missing inputs; valid and invalid workbook rows; Jira allow/deny behavior; and report sections/download output. Use source values and expected calculations in each fixture so reconciliation is reproducible.

## Recommended Resolution Order

1. Use the B-01 through B-07 and G-01 through G-06 assumptions for MVP design and estimation; validate identity, role isolation, and RAG assumptions with stakeholders before production use.
2. Update `specification.md` to incorporate the confirmed C-01 through C-03 decisions and the accepted MVP assumptions, especially transient download behavior and optional history metrics.
3. Confirm the provisional security, performance, persistence, and API-resilience assumptions in Q-01 through Q-05 with the deployment owners, then use A-01/A-02 to finalize release scope and acceptance tests.
