# Module 17 Completion Report

## Specification Contents
~~~markdown
# Feature Specification: Jira Delivery Insights Web Application

**Feature Branch**: `not-created`  
**Created**: 2027-01-01  
**Status**: Draft  
**Input**: The combined functional scope of `../../project_spec.md` and `../../requirements.md`, with Jira Data Center, individual user authentication, and the web-application platform clarified by the user.

## Summary

Provide an internal web application with two capabilities:

1. A Jira sprint progress dashboard for viewing active, past, and future sprints.
2. An on-demand Jira stakeholder status report generator that combines Jira data with a user-provided Excel workbook and produces a reviewable PowerPoint deck.

The application uses the project technology standards in [constitution.md](./constitution.md). The source documents' Forge gadget and standalone Windows command-line delivery models are replaced by this web application; their user-facing functional requirements are retained where applicable. Jira Cloud requirements are superseded by the user's selection of Jira Data Center. Confluence workflows are not included because neither source document defines them.

Users download the Excel template, upload a completed `.xlsx` workbook, generate a report on demand, and download the resulting `.pptx`. The application does not provide a Forge gadget or local command-line/file-system workflow.

## User Scenarios & Testing

### User Story 1 - Inspect sprint progress (Priority: P1)

As a team member, Scrum Master, or manager with Jira access, I want to see a concise view of sprint progress so that I can understand delivery status and navigate to the relevant Jira issues.

**Why this priority**: Sprint visibility is a primary capability in `requirements.md`.

**Independent Test**: Connect as a Jira-authorized user, open the dashboard, select a board and sprint, and compare every displayed count and estimate with the user's Jira-visible sprint issues.

**Acceptance Scenarios**:

1. **Given** the user has access to a configured Scrum board with an active sprint, **When** the user opens the dashboard, **Then** the active sprint is selected by default and its goal, issue counts by status, completed and remaining estimated story points, and unestimated-issue count are shown.
2. **Given** the user selects a past or future sprint, **When** the sprint data loads, **Then** the dashboard shows that sprint's data and does not substitute active-sprint data.
3. **Given** an issue has no story-point estimate, **When** sprint totals are calculated, **Then** the issue remains in issue counts, is flagged as unestimated, and contributes no points to completed or remaining totals.
4. **Given** an issue is in Jira's standard Done status category, **When** completion is calculated, **Then** its estimate is counted as completed; issues in other categories are counted as remaining.
5. **Given** the user selects a summary or an issue in a drill-down, **When** they follow its link, **Then** they reach the relevant Jira issue or issues.
6. **Given** the dashboard is open, **When** the user manually refreshes it, **Then** the displayed data is refreshed; **And** when the dashboard is idle, **Then** it does not poll Jira automatically.

### User Story 2 - Generate a stakeholder report (Priority: P1)

As a Delivery Manager, I want to generate a weekly stakeholder PowerPoint report from Jira and project inputs so that I can review and edit it before sharing it with stakeholders.

**Why this priority**: The report generator is the primary workflow described in `project_spec.md`.

**Independent Test**: Provide valid Jira access and a workbook containing representative data, generate a report, and verify its date windows, Jira scope, RAG assessments, required content, and downloadable PowerPoint output.

**Acceptance Scenarios**:

1. **Given** Jira is available and a valid workbook is supplied, **When** the Delivery Manager requests a report, **Then** the system generates a PowerPoint for the most recent Monday in `Asia/Kolkata` and offers it for download.
2. **Given** the report date is Monday, **When** the report is generated, **Then** that same day is used as the report date.
3. **Given** the report date is `D`, **When** the report periods are calculated, **Then** accomplishments cover `[D - 14 days, D)` and plans cover `[D, D + 14 days)` using `Asia/Kolkata` calendar dates.
4. **Given** Jira issue history establishes that an issue was completed during the accomplishment window, **When** report content is assembled, **Then** it may be included as a recent accomplishment; **And** if no completion date is established, **Then** the system does not claim it was completed during that window.
5. **Given** the workbook or Jira source contains no optional items for a report section, **When** the deck is produced, **Then** the section is omitted or clearly marked as having no supplied items, and no content is invented.
6. **Given** the deck is generated, **When** the Delivery Manager downloads it, **Then** it is available for review and editing and is not automatically distributed to stakeholders.

### User Story 3 - Prepare and validate report inputs (Priority: P1)

As a Delivery Manager, I want a workbook template and clear input validation so that report content is complete and data issues can be corrected before generation.

**Why this priority**: The report depends on structured supplemental project inputs.

**Independent Test**: Download the template, upload a correctly structured workbook and then a workbook with missing headers, malformed rows, and invalid values; verify that valid data is accepted and each invalid input is identified clearly.

**Acceptance Scenarios**:

1. **Given** the Delivery Manager requests the workbook template, **When** the template is downloaded, **Then** it contains all required sheets and documented column headers.
2. **Given** a workbook is missing a required sheet or column, **When** the user requests report generation, **Then** generation is blocked and the error identifies the missing sheet or column.
3. **Given** a workbook contains invalid row values, **When** it is validated, **Then** the errors identify the affected sheet, row, and value or field, and malformed content is not silently dropped.
4. **Given** a workbook is valid and optional cells are blank, **When** the report is generated, **Then** the blank optional values do not cause an error or fabricated content.

### User Story 4 - Handle unavailable or unauthorized data safely (Priority: P1)

As a user, I want clear feedback when Jira data is unavailable or I lack permission so that I can distinguish an access or service problem from a true zero value.

**Independent Test**: Exercise expired/invalid authentication, denied Jira permissions, failed Jira requests, empty search results, and unavailable history; verify explicit errors or unavailable-data states without leakage or success-shaped fallbacks.

**Acceptance Scenarios**:

1. **Given** Jira rejects the user's credentials or access, **When** dashboard or report data is requested, **Then** the application reports an actionable authorization error and does not substitute another user's credentials or data.
2. **Given** Jira or workbook data is unavailable, **When** a metric or report section depends on it, **Then** the application distinguishes unavailable data from a true zero or an empty result.
3. **Given** the user cannot view an issue in Jira, **When** the dashboard or report is generated, **Then** the application does not expose that issue's data.

## Requirements

### Functional Requirements

#### Identity, access, and configuration

- **FR-001**: The application MUST authenticate each user to Jira Data Center as that individual user and MUST respect the user's Jira permissions for all dashboard and report data.
- **FR-002**: The application MUST NOT use a shared Jira account to bypass an individual user's access, and MUST NOT expose credentials in client code, generated reports, logs, or user-facing errors.
- **FR-003**: The application MUST support configuration of the Jira Data Center base URL, project key, Scrum board, and report JQL. The initial project key is `SAMPLE_PROJECT`; the Jira base URL and board are deployment-specific.
- **FR-004**: The dashboard MUST scope issues to the intersection of the selected board's saved filter, selected sprint, configured project, and Stories/Bugs; it MUST NOT apply the report JQL. The report MUST scope issues to the intersection of the selected board's saved filter, configured report JQL, configured project, and Stories/Bugs. If multiple boards are available, the user MUST be able to select the board that defines the sprint list. This scope is a provisional MVP assumption to confirm in Phase 0.
- **FR-005**: Jira access MUST be limited to the permissions needed to read the selected project, board, issues, and relevant issue history. The application MUST NOT modify Jira issues or sprint data.

#### Sprint dashboard

- **FR-006**: The dashboard MUST select the active sprint by default and allow the user to select past and future sprints on the selected Scrum board.
- **FR-007**: Sprint issue scope MUST include Stories and Bugs.
- **FR-008**: The dashboard MUST show the sprint goal, issue counts by Jira status, completed versus remaining story points, and a count or flag for issues without estimates.
- **FR-009**: The dashboard MUST use the Jira Story Points field for both Stories and Bugs. Issues without an estimate MUST remain in issue counts, be visibly flagged, and be excluded from story-point totals.
- **FR-010**: An issue MUST be treated as completed when its Jira status belongs to the standard Done status category. Other in-scope issues MUST be treated as remaining for the story-point summary.
- **FR-011**: When authoritative Jira history or report data is available, the dashboard MUST show a burndown chart for the selected sprint. If the required history is unavailable, the chart MAY be omitted with a concise “History unavailable” indication; the application MUST NOT fabricate a trend or report unavailable data as zero.
- **FR-012**: When authoritative Jira sprint-membership history is available, the dashboard MUST show work added to and removed from the sprint after it began. If the required history is unavailable, these metrics MAY be omitted with a concise “History unavailable” indication; the application MUST NOT fabricate changes or report unavailable data as zero.
- **FR-013**: Summary information MUST provide a way to drill down to the relevant Jira issues and MUST link to those issues in Jira.
- **FR-014**: Dashboard data MUST refresh when the dashboard is opened and when the user manually requests a refresh. The application MUST NOT automatically poll Jira for updates.
- **FR-015**: The default dashboard view MUST be concise, with issue-level details available through drill-down. The layout MUST be responsive, use accessible contrast, and require no unapproved special branding.

#### Weekly stakeholder report

- **FR-016**: The Delivery Manager MUST be able to generate a report on demand. The application MUST NOT schedule reports or automatically poll Jira for report generation.
- **FR-017**: The report date MUST be the most recent Monday on or before the run date, calculated in `Asia/Kolkata`.
- **FR-018**: The accomplishment window MUST be `[report date - 14 days, report date)` and the plan window MUST be `[report date, report date + 14 days)`, using local calendar dates in `Asia/Kolkata`.
- **FR-019**: The report MUST include project progress; overall and milestone RAG; accomplishments; the upcoming plan; and supplied decisions, risks, issues, blockers, and stakeholder asks.
- **FR-020**: The report's Jira scope MUST be Stories and Bugs in the configured project/board scope selected by configurable JQL. Jira status and status category MUST be used for issue counts and completion; the standard Done status category MUST be treated as complete.
- **FR-021**: Jira completion history MUST be used to identify work completed during the lookback window when available. The application MUST NOT claim a completion date that Jira data does not establish.
- **FR-022**: The report MUST NOT include story points, capacity, budget, or other unconfirmed measures unless their source and calculation are explicitly configured.
- **FR-023**: Milestone RAG MUST follow these rules:
  - **Green** when milestones are on plan and there is no unresolved critical blocker.
  - **Amber** when a milestone is forecast to slip by up to two weeks, or a material issue needs attention.
  - **Red** when a key milestone is forecast to slip by more than two weeks, a critical path is blocked, or a major target has been missed.
- **FR-024**: Overall project RAG MUST be the most severe milestone RAG, elevated to Red when a project-level critical-path blocker or missed major target is recorded. If evidence is insufficient, the report MUST show **Unknown / not assessed** and identify the missing information rather than infer Green.
- **FR-025**: The PowerPoint MUST use concise stakeholder-oriented language and include, as supported by supplied data:
  1. Title, project name, report date, and covered periods.
  2. Executive summary, overall RAG, progress summary, and important stakeholder attention items.
  3. Delivery progress and supported issue counts.
  4. Milestones with supplied baseline/forecast dates, status, and commentary.
  5. Accomplishments in the lookback window.
  6. Plans for the next two weeks.
  7. Risks, issues, and blockers with supplied impact, owner, mitigation/next action, and stakeholder-attention information.
  8. Decisions and stakeholder asks with supplied requested party and needed-by date.
- **FR-026**: Each report MUST be generated transiently and offered as a `.pptx` download for Delivery Manager review. It MUST NOT be automatically sent to stakeholders or retained by the application. Its filename MUST identify the project key and report date. Each generation MUST return a new download; local filename collision behavior is handled by the user's browser or device.

#### Workbook template and validation

- **FR-028**: The application MUST provide a downloadable `.xlsx` template with these sheets and headers:
  - **Milestones**: `Name`, `Baseline Date`, `Forecast Date`, `Status`, `Commentary`, `Owner`
  - **Accomplishments**: `Description`, `Completed Date`, `Related Jira Key`, `Outcome`
  - **Plan**: `Description`, `Target Date`, `Owner`, `Related Jira Key`, `Dependency`
  - **Risks and Issues**: `Type`, `Description`, `Impact`, `Owner`, `Mitigation or Next Action`, `Status`, `Stakeholder Attention`, `Needed By`
  - **Blockers and Asks**: `Blocker`, `Impact`, `Help or Decision Needed`, `Requested From`, `Needed By`, `Status`
  - **Decisions**: `Decision Needed or Made`, `Context`, `Owner`, `Needed By`, `Status`
- **FR-029**: The application MUST validate the uploaded `.xlsx` workbook, required sheets, headers, and row values, and MUST clearly identify workbook, sheet, column, and invalid-row errors. The provisional MVP upload limit is 10 MB; the final limit must be confirmed in Phase 0.
- **FR-030**: `Risks and Issues.Type` MUST accept `Risk` or `Issue`; `Stakeholder Attention` MUST accept `Yes` or `No`. Dates MUST be valid dates in the supplied workbook. Optional cells MAY be blank.
- **FR-031**: The application MUST NOT silently drop malformed workbook content. It MUST block report generation when required workbook structure is invalid or when invalid values prevent correct report generation.
- **FR-032**: Empty optional sections MUST be omitted or clearly marked as having no items supplied; the application MUST NOT fabricate accomplishments, plans, risks, decisions, milestone dates, or stakeholder asks.

#### Errors and data handling

- **FR-033**: The application MUST report actionable errors for invalid configuration, failed or unauthorized Jira requests, unavailable Jira history, malformed workbook data, and PowerPoint generation or download failures.
- **FR-034**: The application MUST distinguish unavailable data from zero values and empty results in both dashboard and report experiences.
- **FR-035**: The application MUST keep Jira credentials and report data out of client bundles and logs, and MUST enforce per-user access to report data. It MUST NOT persist Jira issue payloads, uploaded workbooks, or generated reports. PostgreSQL MAY retain application configuration, role/identity mappings, and minimal audit metadata. The provisional audit-metadata retention period is 90 days and must be confirmed before implementation; audit records MUST NOT contain credentials or issue payloads.

### Key Entities

- **User Jira identity**: The individual Jira Data Center identity and permissions under which a request is made.
- **Project and board configuration**: Jira base URL, project key, selected Scrum board, and applicable JQL scope.
- **Sprint**: A Scrum board sprint with a goal, date range, issue membership, and status.
- **Sprint issue**: An in-scope Story or Bug with Jira status, status category, estimate where available, and sprint-membership/history information where available.
- **Report input workbook**: The user's milestone, accomplishment, plan, risk/issue, blocker/ask, and decision data.
- **Stakeholder report**: A `.pptx` for one project and report date, assembled from authorized Jira data and validated workbook inputs.

## Success Criteria

- **SC-001**: For every selected sprint, the dashboard displays only Stories and Bugs visible to the signed-in user in the selected board/JQL scope.
- **SC-002**: Dashboard issue counts include unestimated issues, while completed and remaining point totals exclude them; the displayed breakdown reconciles to the Jira-visible issue set.
- **SC-003**: Opening the dashboard or manually refreshing it updates the view, and leaving it idle causes no automatic Jira polling.
- **SC-004**: With valid Jira access and a valid workbook, the Delivery Manager can generate and download a PowerPoint report without using a command-line tool.
- **SC-005**: Generated report dates and both reporting windows match the `Asia/Kolkata` rules for Monday and non-Monday run dates.
- **SC-006**: RAG is consistent with the stated thresholds, and insufficient evidence is displayed as **Unknown / not assessed**, never presumed Green.
- **SC-007**: Invalid workbook structure and values are reported with enough sheet, column, and row detail for the user to correct them; no invalid content is silently omitted.
- **SC-008**: Jira authorization failures, unavailable data, and true zero/empty results are distinguishable, and no user's Jira credentials or unauthorized issue data are exposed to another user.
- **SC-009**: The deck contains all applicable required sections and does not invent information absent from Jira or the workbook.

## Assumptions

- The two source documents contribute separate capabilities to one web application: the sprint dashboard and the weekly stakeholder report generator.
- The web application's technology stack is React 18 with Vite, Node.js with Express, and PostgreSQL 18 via Docker, as established by [constitution.md](./constitution.md).
- Jira Data Center and individual user authentication are authoritative for this specification. The Jira Cloud / Atlassian Forge deployment in `requirements.md` and the shared local-token/Windows CLI delivery assumptions in `project_spec.md` are not implementation targets.
- Jira access for both capabilities is read-only. Report generation combines Jira data with an uploaded workbook; report distribution remains a manual user action.
- Users download the `.xlsx` template and upload a completed workbook; report files are generated transiently and downloaded. Forge, local CLI execution, and server/project-root output are out of scope.
- The dashboard and report issue scopes in FR-004 are the provisional MVP query rules; confirm them in Phase 0.
- A 10 MB `.xlsx` upload limit and 90-day retention for minimal audit metadata are provisional assumptions pending Phase 0 confirmation.
- The initial project key is `SAMPLE_PROJECT`; the Jira base URL, board, and final JQL must be configured for the deployment.
- Confluence is excluded until a separate, approved specification defines its workflows.

## Open Questions

These decisions are required before implementation of the affected behavior:

1. Which Jira Data Center authentication mechanism can provide each user's identity and permissions, and how will the application authenticate its own users?
2. Is board and JQL configuration shared for all users, configurable per user, or managed by an application administrator?
3. Which Jira Data Center endpoint or history source provides reliable completion dates and, when available, burndown and sprint-membership history for the deployed version?
4. Confirm whether the provisional 10 MB `.xlsx` upload limit and 90-day retention period for minimal audit metadata meet deployment requirements.

~~~

## Commit History
~~~text
f4455a3 checklist.md updated
55a91e6 web app development of all 5 tasks
edf8e82 updated specification.md file with new requirements and fixed typos.
2cf8882 Spec file more
acf3881 Spec driven development files
66e0326 Speckit files
657f241 Module 16 completion
6ccd1bb hore: project skeleton for prototype
cc5fd7e Module 15 completion
d4c3f72 Bulk file processing task results
a59b6d0 Batch Operations committed to backlog
af57686 Module 14 completion
17e113a backlog updated with Issue number
deaa53a GitHub Integration with MCP
fdd156e GitHUb MCP added
2e506b3 Module 13 Completion
ddbb500 MCP Server for JIRA is added
92e47b8 MCP server added
dcc66e4 Module 12 completion.
ea7f392 More skills added.
314716b Skills added
81ab11f updated instructions
db4ad3d Updated Instructions
042fe25 JIRA commits
d0de8fb Custom instructions
09dbc60 Status report instruction file
1adb55e Committing all the files
6dcfd90 Added backlog of items
765241d Interview techniques.
~~~

## Commit Count
~~~text
29
~~~

## Project Files
~~~text
.env.example
.gitignore
README.md
client/index.html
client/package.json
client/src/App.test.tsx
client/src/App.tsx
client/src/main.tsx
client/src/styles.css
client/src/test/setup.ts
client/tsconfig.json
client/vite.config.ts
docker-compose.yml
eslint.config.js
package-lock.json
package.json
server/package.json
server/src/app.test.ts
server/src/app.ts
server/src/config/environment.ts
server/src/db/migrate.ts
server/src/db/migrations.ts
server/src/db/pool.ts
server/src/index.ts
server/src/reports/dates.ts
server/src/reports/rag.ts
server/src/reports/reports.test.ts
server/src/reports/workbook.ts
server/tsconfig.json
spec/analyze.md
spec/checklist.md
spec/clarify.md
spec/constitution.md
spec/plan.md
spec/specification.md
spec/tasks.md
~~~