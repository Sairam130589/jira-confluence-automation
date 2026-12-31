# Module 09 Completion Report

## Tracked Files
backlog.md
project_spec.md
requirements.md

## Backlog Commit History
6dcfd90 Added backlog of items

## backlog.md Contents
# Implementation Backlog: Jira Stakeholder Status Report Generator

Priority is **MVP-first**. Tasks marked `[x]` are already implemented in the current project; unchecked tasks are remaining work. Complete phases in the listed order and follow task dependencies where indicated.

## Setup

- [x] Establish the Python project and Windows development workflow.
- [x] Declare runtime and development dependencies for Jira access, Excel, PowerPoint, and testing.
- [x] Load Jira settings from local environment configuration and validate required values.
- [x] Support configured Bearer/PAT and Basic authentication without embedding credentials in source.
- [x] Default the project key and Stories/Bugs JQL while allowing instance-specific board and JQL configuration.
- [ ] Confirm the target Jira Data Center base URL, board ID, final JQL, and permitted token/authentication type with the Jira administrator.
- [ ] Populate the local configuration from the administrator-approved settings; keep actual credentials out of tracked files, logs, and reports.
- [ ] Verify the configured account has only the required read access to the board, selected project, issues, and issue history.
- [ ] Run a setup smoke check against the target instance and resolve connectivity, authorization, or JQL errors before report-generation validation. *(Depends on the preceding configuration and access tasks.)*

## Core Features

- [x] Calculate the most recent Monday in `Asia/Kolkata`, including today when run on Monday.
- [x] Calculate the accomplishment window as `[report date - 14 days, report date)` and the plan window as `[report date, report date + 14 days)`.
- [x] Derive milestone and overall RAG from supplied milestone dates, statuses, risks, and blockers; return `Unknown / not assessed` when evidence is insufficient.
- [x] Count Jira issues by status and treat Jira's standard Done status category as completed.
- [x] Use available Jira resolution dates and workbook completion dates to include only evidenced accomplishments in the lookback window.
- [x] Build the stakeholder PowerPoint with title/date ranges, summary, progress, milestones, accomplishments, plans, risks/issues/blockers, and decisions/asks when provided.
- [x] Create the Excel input template with the six specified data sheets, headers, and basic usage instructions.
- [x] Validate required workbook sheets, headers, row values, dates, and enumerated fields with actionable errors.
- [x] Keep story points, capacity, budget, and unsupported baselines/forecasts out of progress claims.
- [x] Generate a predictable project-key/report-date filename and refuse to overwrite an existing report.
- [x] Review RAG edge cases against the agreed policy, including a material issue needing attention, an explicit critical-path blocker, and a missed major target; ignore resolved attention items so they do not escalate overall RAG.
- [ ] Review generated slide content with representative full and sparse workbooks; preserve concise stakeholder language and ensure long content remains readable without clipping or excessive issue detail.
- [ ] Verify that missing data is presented distinctly from a real zero and that optional empty sections are omitted or explicitly described without inventing content.

## Integration

- [x] Retrieve board configuration and use its saved-filter ID when scoping Jira results.
- [x] Combine board filter, configured project, Stories/Bugs restriction, and configured JQL for issue retrieval.
- [x] Retrieve issue status, status category, summary, assignee, due date, resolution date, and resolution, handling paginated results.
- [x] Read the default root workbook or accept an alternate workbook path through the command line.
- [x] Connect configuration, workbook parsing, Jira retrieval, report-period calculation, and PowerPoint generation in the CLI.
- [x] Report Jira request, configuration, workbook, and output failures rather than silently generating success-shaped partial results.
- [ ] Execute the CLI against the approved Jira Data Center instance; confirm the effective JQL scope and returned issue set with the project owner.
- [ ] Run an end-to-end generation using a representative completed workbook and verify the `.pptx` is created in the project root and opens in PowerPoint.
- [ ] Confirm the configured default workbook filename and output/rerun behavior with the Delivery Manager; document any approved changes before altering defaults.

## Testing

- [x] Cover local-Monday reporting date and the two 14-day reporting windows.
- [x] Cover insufficient RAG evidence, milestone slip thresholds, overall unknown status, and explicit critical-path escalation.
- [x] Cover board/project/type/JQL scoping in the Jira query.
- [x] Cover invalid workbook enum values and successful deck generation with no-overwrite behavior.
- [x] Add boundary tests for Monday and non-Monday runs, timezone date rollover, and inclusion/exclusion at both reporting-window boundaries.
- [x] Add focused RAG tests for Green evidence, a material issue, a blocker that is not critical-path, a missed major target, and inactive/resolved blockers.
- [ ] Test Jira pagination, malformed responses, HTTP/auth failures, and request exceptions; assert errors are actionable and do not include token values.
- [ ] Test workbook missing-sheet/header errors, invalid dates, required-cell errors, blank optional cells, and valid `Yes`/`No` normalization.
- [x] Test that Jira issues lacking completion dates are not reported as lookback accomplishments and that only due dates within the plan window are included.
- [ ] Test empty Jira results separately from unavailable Jira data, and verify neither is misrepresented as the other.
- [ ] Test PowerPoint write failures and output-path collisions for clear errors without overwriting existing files.
- [x] Run the focused test suite and lint checks after implementation changes; resolve regressions before release.

## Documentation

- [x] Document Windows development setup and dependency installation.
- [x] Document local Jira configuration, the need to confirm Data Center authentication with an administrator, and the CLI invocation.
- [x] Document default workbook name, alternate workbook path usage, required workbook sheets, and output naming/no-overwrite behavior.
- [x] Keep `project_spec.md` as the source for report policy and detailed input/output requirements.
- [ ] Document the approved instance-specific board, JQL, and authentication setup without recording secrets.
- [ ] Add concise troubleshooting guidance for common configuration, Jira authorization/connectivity, workbook validation, and output-file errors.
- [ ] Document how to run tests and the release smoke-check steps for the Windows Delivery Manager environment.
