# Implementation Task Analysis

**Reviewed:** [constitution.md](./constitution.md), [specification.md](./specification.md), [clarify.md](./clarify.md), [plan.md](./plan.md), and [tasks.md](./tasks.md)  
**Scope:** Complexity, dependencies, and implementation risks for T001-T037; cross-document gaps and inconsistencies.

## Summary

The 37 tasks form a sensible M0-M6 sequence, but the implementation baseline is not yet fully reconciled: `specification.md` still contains requirements that the user clarified differently. T001 is therefore a true gate, not clerical work. Jira Data Center authentication, scope rules, and report RAG/input interpretation are the largest schedule and correctness risks.

Complexity is relative engineering effort (not a time estimate). Risk is the likelihood/impact of delay or incorrect behavior given the current documents. Dependencies below are the direct dependencies listed in `tasks.md`.

## Task-by-Task Assessment

| Task | Complexity | Risk | Depends on | Assessment |
| --- | --- | --- | --- | --- |
| **T001 - Reconcile the specification** | Medium | High | None | FR-011/012, FR-027, retention, and workbook limits still need edits. Acceptance also requires consistency with plan/clarify, so review all five documents together. |
| **T002 - Verify Jira capabilities and access** | High | High | None | Depends on access to the actual Jira Data Center and test identities. PAT support, board permissions, history APIs, and custom Story Points mapping may differ by deployment. |
| **T003 - Approve roles, configuration, and query scope** | Medium | High | T001 | Requires product and Jira-owner decisions. Incorrect scope semantics can expose or omit issues; keep dashboard and report query rules distinct. |
| **T004 - Approve workbook, RAG, and quality targets** | High | High | T001 | Current RAG assumptions are not fully represented by workbook fields or enumerations. Acceptance requires stakeholder decisions, not just engineering interpretation. |
| **T005 - Approve MVP baseline and test matrix** | Medium | Medium | T002, T003, T004 | Depends on external capability checks and approved behavior. A missing test fixture could allow query, date, or RAG regressions through. |
| **T006 - Scaffold React/Vite client** | Low | Low | T005 | Bounded setup task. Risk is low unless repository/package-manager conventions or the expected client build target are not agreed. |
| **T007 - Scaffold Express API** | Medium | Medium | T005 | Requires API/error conventions and server configuration. No API contract artifact is currently identified, which can cause client/server drift. |
| **T008 - Configure PostgreSQL and migrations** | Medium | Medium | T005 | Requires a minimal approved data model and migration tool. The proposed config/roles/audit data must not accidentally expand to credentials or transient report data. |
| **T009 - Add quality and smoke checks** | Medium | Medium | T006, T007, T008 | Test tooling and local orchestration are not selected. A smoke test that only checks process startup may miss actual client/API/database connectivity failures. |
| **T010 - Integrate application SSO** | High | High | T007, T008, T005 | External identity-provider registration, callback URLs, group claims, and local test setup are not artifacts yet. SSO identity must map consistently to the user's Jira identity. |
| **T011 - Bind Jira credentials to each user** | High | High | T010, T002 | PAT support is conditional on the target Jira version. Credential encryption, session storage, renewal, revocation, and horizontal scaling need a concrete design. |
| **T012 - Enforce roles and data isolation** | High | High | T010, T011, T008 | Authorization spans routes, sessions, config, uploads, and report responses. A UI-only role check would fail the task; isolation needs negative tests. |
| **T013 - Add administrator-managed Jira configuration** | Medium | High | T012, T008 | Base URL and JQL validation are security-sensitive. The documents do not specify whether admins configure settings through a UI, deployment variables, or another mechanism. |
| **T014 - Add session, CSRF, and audit handling** | Medium | High | T010, T011, T012, T013 | Requires a selected session store and an audit-event/retention policy. Cookie and CSRF controls can be misconfigured across local and deployed origins. |
| **T015 - Implement Jira client** | High | High | T011, T002, T007 | Depends on verified endpoints and per-user auth. Jira Data Center API versions, response shapes, and permission behavior are external dependencies. |
| **T016 - Implement query scoping** | High | High | T013, T015, T003 | Board saved-filter/JQL intersection is a core correctness and access boundary. Complex or unsupported JQL and filter permissions can invalidate assumptions. |
| **T017 - Add pagination and resilience** | Medium | Medium | T015 | Timeouts and retries are bounded, but rate-limit behavior and partial-page semantics must be tested against Jira. Retrying only read-only requests limits side-effect risk. |
| **T018 - Normalize Jira issues and estimates** | Medium | Medium | T016, T017 | Custom field IDs, status categories, missing/zero estimates, and decimal precision require representative fixtures. |
| **T019 - Implement optional history** | High | High | T015, T017, T002 | Sprint burndown, membership changes, and completion history have different data sources and permissions. Unavailable dashboard history is acceptable; unavailable completion history must not create false report claims. |
| **T020 - Add dashboard API operations** | Medium | Medium | T018, T019, T012 | Requires stable response types and per-user board/sprint authorization. Empty, unavailable, denied, and failed states must remain distinct. |
| **T021 - Calculate sprint summaries** | Medium | Medium | T018, T020 | Calculation is bounded once semantics are approved. Current-state treatment of past sprints and membership-change accounting are assumptions that must not be presented as historical snapshots. |
| **T022 - Build dashboard navigation and selection** | Medium | Medium | T006, T020 | Board/sprint selection and no/multiple-active-sprint states require coherent async UI handling and stale-request cancellation. |
| **T023 - Render metrics and drill-downs** | Medium | Medium | T021, T022 | Metric presentation must match API scope. Jira links need to use the approved base URL and must not reveal issue data outside the user's permissions. |
| **T024 - Implement refresh and UI states** | Medium | Medium | T022, T023 | Must refresh on open/manual action without polling. Avoid showing stale results as current after a failed refresh. |
| **T025 - Test dashboard scenarios** | Medium | Medium | T020, T021, T022, T023, T024 | Coverage depends on stable fixtures and an explicit expected issue set. Proving absence of polling and testing denied Jira identities may require integration-test support. |
| **T026 - Generate workbook template** | Low | Medium | T005, T007 | File generation is straightforward, but the sheet schema, required fields, instructions, and status enums must be approved first. |
| **T027 - Upload and validate workbooks** | High | High | T026, T012, T007 | Excel parsing is an input-security boundary. File limits, formulas, external links, partially populated rows, and error aggregation need tests; transient cleanup must cover failures. |
| **T028 - Calculate report date/windows** | Low | Low | T005, T007 | Small deterministic utility. Main risk is using server-local dates instead of `Asia/Kolkata` and getting half-open interval boundaries wrong. |
| **T029 - Assemble report data** | High | High | T016, T018, T019, T027, T028 | Combines two sources with different authority and dates. Deduplication, Jira-key joins, and conflict reporting can materially change stakeholder content. |
| **T030 - Calculate milestone/project RAG** | High | High | T004, T027, T029 | Current source data lacks explicit key-milestone/critical-path fields and fixed status enums. The provisional assumption that any active blocker is Red may overstate project risk. |
| **T031 - Generate PowerPoint** | High | High | T029, T030 | Presentation layout, output volume, hyperlinks, rendering library, and visual regression criteria are not selected. The specification defines content, not a complete deck design. |
| **T032 - Deliver transient download and cleanup** | Medium | High | T031, T012, T014 | Authorization and cleanup must hold on success, error, timeout, and disconnect. Repeated same-name downloads are controlled by the client/browser, not server overwrite logic. |
| **T033 - Test report/workbook scenarios** | Medium | Medium | T026, T027, T028, T029, T030, T031, T032 | Binary deck output is harder to assert than structured data. Tests should validate extracted content/metadata and use a golden visual check only if a design baseline exists. |
| **T034 - Run integrated end-to-end tests** | High | High | T025, T033 | Requires realistic Jira fixtures or a test instance, separate authorized/denied identities, and deterministic integration setup. |
| **T035 - Verify performance and accessibility** | High | High | T034 | Performance depends on Jira network latency and fixture size; p95 needs a defined test environment and repeated-run methodology. WCAG checks need manual keyboard/screen-reader review in addition to automated scans. |
| **T036 - Verify security and data lifecycle** | High | High | T014, T027, T032, T034 | Requires security test coverage, inspection of persistent storage/logs, and lifecycle tests. The 90-day audit retention assumption needs an operational deletion mechanism. |
| **T037 - Prepare deployment and sign-off** | Medium | High | T009, T034, T035, T036 | Only local Docker operation is currently defined. Production host, TLS termination, SSO setup, secrets provisioning, backup ownership, and deployment rollback are still unknown. |

## Cross-Document Gaps and Contradictions

### X-01 - The feature specification has not absorbed confirmed decisions

`clarify.md` resolves transient downloads, optional history metrics, and workbook upload/no-Forge delivery. `specification.md` still:

- Requires an overwrite policy in FR-027 even though reports are transient.
- Says FR-011/FR-012 must show unavailable history rather than allowing the metrics to be skipped.
- Leaves report retention, duplicate behavior, and workbook upload limits open.

`plan.md` and `tasks.md` correctly place reconciliation in Phase 0/T001, but implementation should not proceed on the unreconciled requirements.

### X-02 - Query scope differs between the specification and the assumed implementation

FR-004 scopes sprint and report data to the board filter and applicable configured JQL. `clarify.md` B-04 and T016 assume report JQL applies only to report generation, while dashboard scope is board + sprint + project + Stories/Bugs. This is a sensible separation of the two source requirements, but the rule must be copied into the feature specification and acceptance tests.

### X-03 - RAG implementation assumptions exceed the source data model

The source policy mentions key milestones, material issues, critical-path blockers, and major targets, but the workbook has no explicit criticality or key-milestone fields. B-07 assumes all milestones are key and every active blocker is project-level Red. That is deterministic but may produce overly severe RAG. Confirm this policy or add explicit workbook fields/status enums before T004/T030 are treated as complete.

### X-04 - User-confirmed decisions and provisional assumptions are mixed

C-01 through C-03 are user-confirmed. SSO, per-user PAT, roles, one-project configuration, 90-day audit retention, 10 MB upload size, 500-issue performance fixtures, and RAG interpretation are planning assumptions in `clarify.md`, not user-approved requirements. `tasks.md` sometimes phrases these as acceptance criteria. Keep them labeled provisional until T003/T004/T005 approval.

### X-05 - PostgreSQL purpose is assumed, not specified by the feature requirements

The constitution mandates PostgreSQL for durable relational data, while `plan.md`/`clarify.md` propose storing configuration, role mappings, and audit metadata only. No schema, identity-linkage model, audit event fields, or retention/deletion implementation artifact exists yet. Keep Jira credentials and transient report inputs out of the database as planned.

## Missing Tasks or Artifacts

1. **Report-generation client flow:** T027 covers upload validation and T032 covers the download response, but no task explicitly builds the client workflow to download the template, select/upload a workbook, display validation errors, start generation, show progress, and download the result. Add a UI task depending on T022, T026, T027, and T032, or expand T032 with equivalent client acceptance criteria.
2. **Admin configuration UI or deployment contract:** T013 defines persisted admin settings but does not specify a user interface or a deployment-only configuration mechanism. Decide which one is in scope and add an artifact/task.
3. **API contract/domain model:** M1 expects a documented client/server API boundary, but no task creates an OpenAPI or equivalent request/response contract for identity, board/sprint, workbook, and report operations.
4. **Authentication/session design:** No ADR or deployment checklist captures the SSO provider, Jira PAT support, callback configuration, token/session store, and horizontal-scaling behavior. T002/T010/T011 should produce and use this artifact.
5. **Workbook data dictionary and RAG decision table:** The plan relies on `clarify.md` assumptions, but exact status enums and criticality indicators remain open. The generated template and validation code need an approved schema plus sample rows and expected RAG outcomes.
6. **PowerPoint design baseline:** Required sections exist, but there is no approved sample deck, layout/branding rule, slide overflow policy test fixture, or visual acceptance baseline.
7. **Integration/performance test environment:** T002/T034/T035 require real Jira identity and representative data, but no test instance, safe test project, synthetic fixture strategy, or benchmark-run protocol is identified.
8. **Production deployment and operations artifact:** T037 mentions deployment documentation, but target hosting, TLS/SSO provisioning, secret management, database restore/rollback, and operational ownership are not defined.
9. **Explicit database restore and retention verification:** Migrations and backup are mentioned, but no task tests backup restoration or the 90-day audit deletion behavior.
10. **Workbook size boundary tests:** The 10 MB cap is provisional, but T027/T033 do not explicitly test just-under/over-limit cases or cleanup after upload rejection.

## Dependency and Sequencing Review

- **Phase 0 is the critical path.** T002 depends on access to Jira administrators and a representative Jira instance. T003/T004 need product-owner decisions. M0 must remain a hard gate for T010-T019.
- **T001 should precede implementation work.** It reconciles the user decisions with FR-011/012/027 and the clarified data lifecycle. Other environment discovery can proceed in parallel.
- **Identity is a high-risk predecessor.** T010-T012 underpin all Jira reads and user isolation. T015 must not be implemented against a shared or unverified Jira identity.
- **Report UI work is missing.** Backend upload/download tasks alone do not deliver the user-confirmed browser workflow.
- **T031/T032 depend on unresolved output/design details.** A sample deck or approved visual criteria should be added before report acceptance is judged.
- **T035/T036 need test infrastructure.** Plan fixture data, performance measurement, and security evidence early rather than waiting until the final phase.
- **Several tasks are independently parallelizable after M0:** client/API/database scaffolding (T006-T008); workbook template and report-date utility (T026/T028); and security/accessibility test preparation. The task file marks only T006-T008 as parallel, but does not state the other opportunities.

## Recommended Updates

1. Reconcile `specification.md` before development, particularly FR-004, FR-011/012, FR-027, retention, and upload limits.
2. Add explicit client-side report workflow and configuration-surface tasks, or expand existing tasks to cover those user-visible flows.
3. Create the API/domain contract, Jira auth/configuration decision record, workbook schema, RAG decision table, and report visual baseline as Phase 0/1 deliverables.
4. Convert all provisional assumptions into approved decisions or documented release limitations before M0 closes.
5. Add test acceptance for workbook size boundaries, audit retention/restore, report generation cancellation/cleanup, and the performance test dataset/method.
