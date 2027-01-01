# Implementation Backlog: Jira Stakeholder Status Report Generator

Priority is **MVP-first**. Tasks marked `[x]` are already implemented in the current project; unchecked tasks are remaining work. Complete phases in the listed order and follow task dependencies where indicated.

Routing labels: **MCP** marks Jira-facing tasks that the available Jira MCP server can assist with; **custom skill** marks workspace-specific implementation, testing, review, or documentation. MCP access does not replace administrator confirmation or approval.

## Setup

- [x] Establish the Python project and Windows development workflow. — custom skill
- [x] Declare runtime and development dependencies for Jira access, Excel, PowerPoint, and testing. — custom skill
- [x] Load Jira settings from local environment configuration and validate required values. — custom skill
- [x] Support configured Bearer/PAT and Basic authentication without embedding credentials in source. — custom skill
- [x] Default the project key and Stories/Bugs JQL while allowing instance-specific board and JQL configuration. — custom skill
- [ ] Confirm the target Jira Data Center base URL, board ID, final JQL, and permitted token/authentication type with the Jira administrator. — MCP — GitHub issue #1 — Batch Operations: Single Request
- [ ] Populate the local configuration from the administrator-approved settings; keep actual credentials out of tracked files, logs, and reports. — custom skill — GitHub issues #2, #5, #13 — Batch Operations: Script Automation
- [ ] Verify the configured account has only the required read access to the board, selected project, issues, and issue history. — MCP — GitHub issues #3, #6, #9, #11, #12
- [ ] Run a setup smoke check against the target instance and resolve connectivity, authorization, or JQL errors before report-generation validation. *(Depends on the preceding configuration and access tasks.)* — custom skill — GitHub issues #4, #7, #8, #10, #14

## Core Features

- [x] Calculate the most recent Monday in `Asia/Kolkata`, including today when run on Monday. — custom skill
- [x] Calculate the accomplishment window as `[report date - 14 days, report date)` and the plan window as `[report date, report date + 14 days)`. — custom skill
- [x] Derive milestone and overall RAG from supplied milestone dates, statuses, risks, and blockers; return `Unknown / not assessed` when evidence is insufficient. — custom skill — Batch Operations: Script Automation
- [x] Count Jira issues by status and treat Jira's standard Done status category as completed. — custom skill — Batch Operations: Script Automation
- [x] Use available Jira resolution dates and workbook completion dates to include only evidenced accomplishments in the lookback window. — custom skill — Batch Operations: Script Automation
- [x] Build the stakeholder PowerPoint with title/date ranges, summary, progress, milestones, accomplishments, plans, risks/issues/blockers, and decisions/asks when provided. — custom skill — Batch Operations: Script Automation
- [x] Create the Excel input template with the six specified data sheets, headers, and basic usage instructions. — custom skill — Batch Operations: Script Automation
- [x] Validate required workbook sheets, headers, row values, dates, and enumerated fields with actionable errors. — custom skill — Batch Operations: Script Automation
- [x] Keep story points, capacity, budget, and unsupported baselines/forecasts out of progress claims. — custom skill
- [x] Generate a predictable project-key/report-date filename and refuse to overwrite an existing report. — custom skill
- [x] Review RAG edge cases against the agreed policy, including a material issue needing attention, an explicit critical-path blocker, and a missed major target; ignore resolved attention items so they do not escalate overall RAG. — custom skill
- [ ] Review generated slide content with representative full and sparse workbooks; preserve concise stakeholder language and ensure long content remains readable without clipping or excessive issue detail. — custom skill — Batch Operations: Iterative Reread
- [ ] Verify that missing data is presented distinctly from a real zero and that optional empty sections are omitted or explicitly described without inventing content. — custom skill — Batch Operations: Script Automation

## Integration

- [x] Retrieve board configuration and use its saved-filter ID when scoping Jira results. — MCP
- [x] Combine board filter, configured project, Stories/Bugs restriction, and configured JQL for issue retrieval. — custom skill
- [x] Retrieve issue status, status category, summary, assignee, due date, resolution date, and resolution, handling paginated results. — MCP — Batch Operations: Script Automation
- [x] Read the default root workbook or accept an alternate workbook path through the command line. — custom skill — Batch Operations: Script Automation
- [x] Connect configuration, workbook parsing, Jira retrieval, report-period calculation, and PowerPoint generation in the CLI. — custom skill — Batch Operations: Script Automation
- [x] Report Jira request, configuration, workbook, and output failures rather than silently generating success-shaped partial results. — custom skill
- [ ] Execute the CLI against the approved Jira Data Center instance; confirm the effective JQL scope and returned issue set with the project owner. — custom skill — Batch Operations: Iterative Reread
- [ ] Run an end-to-end generation using a representative completed workbook and verify the `.pptx` is created in the project root and opens in PowerPoint. — custom skill — Batch Operations: Iterative Reread
- [ ] Confirm the configured default workbook filename and output/rerun behavior with the Delivery Manager; document any approved changes before altering defaults. — custom skill

## Testing

- [x] Cover local-Monday reporting date and the two 14-day reporting windows. — custom skill — Batch Operations: Script Automation
- [x] Cover insufficient RAG evidence, milestone slip thresholds, overall unknown status, and explicit critical-path escalation. — custom skill — Batch Operations: Script Automation
- [x] Cover board/project/type/JQL scoping in the Jira query. — custom skill — Batch Operations: Script Automation
- [x] Cover invalid workbook enum values and successful deck generation with no-overwrite behavior. — custom skill — Batch Operations: Script Automation
- [x] Add boundary tests for Monday and non-Monday runs, timezone date rollover, and inclusion/exclusion at both reporting-window boundaries. — custom skill — Batch Operations: Script Automation
- [x] Add focused RAG tests for Green evidence, a material issue, a blocker that is not critical-path, a missed major target, and inactive/resolved blockers. — custom skill — Batch Operations: Script Automation
- [ ] Test Jira pagination, malformed responses, HTTP/auth failures, and request exceptions; assert errors are actionable and do not include token values. — custom skill — Batch Operations: Script Automation
- [ ] Test workbook missing-sheet/header errors, invalid dates, required-cell errors, blank optional cells, and valid `Yes`/`No` normalization. — custom skill — Batch Operations: Script Automation
- [x] Test that Jira issues lacking completion dates are not reported as lookback accomplishments and that only due dates within the plan window are included. — custom skill — Batch Operations: Script Automation
- [ ] Test empty Jira results separately from unavailable Jira data, and verify neither is misrepresented as the other. — custom skill — Batch Operations: Script Automation
- [ ] Test PowerPoint write failures and output-path collisions for clear errors without overwriting existing files. — custom skill — Batch Operations: Script Automation
- [x] Run the focused test suite and lint checks after implementation changes; resolve regressions before release. — custom skill

## Documentation

- [x] Document Windows development setup and dependency installation. — custom skill
- [x] Document local Jira configuration, the need to confirm Data Center authentication with an administrator, and the CLI invocation. — custom skill
- [x] Document default workbook name, alternate workbook path usage, required workbook sheets, and output naming/no-overwrite behavior. — custom skill
- [x] Keep `project_spec.md` as the source for report policy and detailed input/output requirements. — custom skill
- [ ] Document the approved instance-specific board, JQL, and authentication setup without recording secrets. — custom skill — Batch Operations: Iterative Reread
- [ ] Add concise troubleshooting guidance for common configuration, Jira authorization/connectivity, workbook validation, and output-file errors. — custom skill — Batch Operations: Iterative Reread
- [ ] Document how to run tests and the release smoke-check steps for the Windows Delivery Manager environment. — custom skill
