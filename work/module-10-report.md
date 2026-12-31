# Module 10 Completion Report

## Instruction Files
```text
    Directory: C:\Users\SairamKumar\OneDrive - EPAM\7. Manager.AI\interview-techniques\instructions

Mode                 LastWriteTime         Length Name                                                                 
----                 -------------         ------ ----                                                                 
-a---l        31-12-2026     17:10            352 create-status-report.agent.md                                        
-a---l        31-12-2026     17:27           4820 jira-sprint-summary.agent.md                                         
-a---l        31-12-2026     17:27            514 main.agent.md                                                        
```

## main.agent.md Contents
````markdown
# Instructions Catalog

Each entry below is an instruction file with a one-line description.

---

- [`./instructions/create-status-report.agent.md`](./create-status-report.agent.md) — Create concise weekly team status reports.
  + Keywords: weekly status report, team status, status report
- [`./instructions/jira-sprint-summary.agent.md`](./jira-sprint-summary.agent.md) — Fetch Jira sprint data and format it as a summary table.
  + Keywords: Jira sprint, sprint summary, issue data, sprint table
````

## Sample Instruction
- File: jira-sprint-summary.agent.md
- Contents:
````markdown
# Jira Sprint Summary Instructions

Fetch issue data for a selected Jira sprint and format the results as a concise, traceable summary. Use the viewer's Jira identity and permissions. The active sprint is the default unless the user selects a different sprint.

## Input format

Use the configured Jira Cloud site, Scrum board ID, selected sprint ID, project scope, and Story Points field ID. Do not assume a board or custom field ID when it has not been configured.

Fetch sprint metadata from `GET /rest/agile/1.0/board/{boardId}/sprint/{sprintId}` and sprint issues from `GET /rest/agile/1.0/sprint/{sprintId}/issue`. Request at least `summary`, `issuetype`, `status`, `project`, the configured Story Points field, and the sprint field. Retrieve all pages using the API's pagination metadata. Use Jira's sprint report or authorized issue history when needed to determine work added or removed after sprint start and daily burndown values; do not infer these from the current issue list.

Consume the API response as JSON with sprint metadata and an `issues` array. Each issue should retain its Jira `key` and `fields` object. Use sprint `id`, `name`, `goal`, `state`, `startDate`, `endDate`, and `completeDate` when present. Treat absent or inaccessible fields as unavailable, not as zero or empty facts.

## Processing steps

1. Confirm that the selected board and sprint are in scope. If no sprint was selected, choose the active sprint for the configured board. Do not combine issues from other sprints.
2. Validate the sprint response, issue array, pagination, issue keys, and required fields. Fetch every page before calculating totals. Surface Jira/API errors; never present partial results as complete.
3. Include only Stories and Bugs from the configured project and selected sprint. Respect the viewer's Jira permissions and the selected board's scope.
4. Count each included issue once. Group issue counts by Jira status name. An issue is completed only when its status category key is `done`; all other included issues are remaining.
5. Sum valid, non-negative numeric Story Points separately for completed and remaining issues. Issues with a missing or invalid estimate remain in issue counts and are flagged as unestimated, but are excluded from point totals. Show point totals as unavailable if the source field cannot be read; do not imply that an unavailable estimate equals zero.
6. Calculate added and removed work only from reliable sprint-report or history data relative to the sprint start. Show counts and point totals separately where those values are available. If that evidence is unavailable, state “Not available.”
7. Preserve daily burndown values only when an authoritative source supplies them. Do not manufacture daily snapshots from current status or estimate values.
8. Keep issue keys available as Jira links for drill-down. Use summaries as provided by Jira; do not invent descriptions, goals, dates, estimates, or status explanations.

## Output format

Return Markdown with the sprint name and date range, followed by one summary table with one row for the selected sprint. Use ISO dates (`YYYY-MM-DD`) when dates are available.

| Sprint | Goal | Issues (total / done / remaining) | Story Points (total / done / remaining) | Unestimated | By status | Added after start | Removed after start |
|---|---|---:|---:|---:|---|---:|---:|

Format issue and point values as `N / N / N`. For added and removed work, show issue counts and point totals when both are available (for example, `2 issues / 5 points`); otherwise use `Not available`. Use `Not provided` for a missing sprint goal. List status counts in the “By status” cell as `Status: count`, separated by semicolons.

After the summary, include a compact issue detail table only when issue-level traceability or unestimated issue review is needed. Its columns are `Issue`, `Summary`, `Type`, `Status`, `Story Points`; link the issue key to its Jira browse page. If burndown values are requested and available, provide a separate date/value table for the chart input.

## Constraints

- Do not expose data the current viewer cannot access, credentials, tokens, or authorization headers.
- Do not silently truncate paginated results, silently drop malformed issues, or report success after an API failure. Explain any excluded or unavailable data.
- Do not count an issue more than once, treat missing estimates as zero, or include non-Story/Bug work items.
- Do not label an issue complete based only on its resolution text; use the Jira `done` status category.
- Do not claim added/removed work or a burndown trend without sprint report/history evidence.
- Keep the summary concise, use consistent date and number formats, and distinguish a genuine zero from unavailable data.
````
