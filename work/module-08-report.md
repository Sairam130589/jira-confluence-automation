# Module 08 Completion Report

## Tracked Files
project_spec.md
requirements.md

## Spec Commit History
765241d Interview techniques.

## project_spec.md Contents
# Weekly Jira Stakeholder Status Report Generator

## 1. Purpose

Generate a concise, professional PowerPoint status report for the Data Transformation project. The report combines Jira delivery data with stakeholder-facing information maintained in an Excel workbook. The Delivery Manager generates and reviews the deck on demand before sharing it with client stakeholders, project sponsors, and executives.

## 2. Confirmed requirements

- **Jira:** Jira Data Center; project key `SAMPLE_PROJECT`; one Scrum board.
- **Work item scope:** Stories and Bugs selected by a configurable JQL query.
- **Report cadence:** Weekly, generated on demand.
- **Report date:** The most recent Monday, including the current day when run on Monday.
- **Timezone:** `Asia/Kolkata`.
- **Reporting windows:** Accomplishments from the 14 calendar days before the report date; plans for the 14 calendar days after it.
- **Output:** PowerPoint deck saved in the project root.
- **Audience:** Client, project sponsors, and executives.
- **Required content:** Project progress; overall and milestone RAG; accomplishments and upcoming plan; decisions, risks, issues, blockers, and help needed from stakeholders.
- **Supplemental input:** An Excel workbook in the project root. A template should be created during implementation.
- **Review:** The Delivery Manager reviews the generated deck.
- **Run environment:** The Delivery Manager's Windows machine.
- **Historical reports:** Generate for the most recent Monday only.

## 3. User workflow

1. Configure the Jira base URL, board, JQL, and approved token type locally.
2. Fill in the project input workbook and save it in the project root.
3. Run the generator on demand.
4. The generator calculates the report date in `Asia/Kolkata`, reads Jira and workbook data, and creates the PowerPoint deck in the project root.
5. The Delivery Manager reviews and edits the deck as needed before distribution.

The report date is the most recent Monday on or before the local run date. The accomplishment window is `[report date - 14 days, report date)` and the plan window is `[report date, report date + 14 days)`, using local calendar dates in `Asia/Kolkata`.

## 4. Report contents

The deck should use concise stakeholder-oriented language and avoid overloading slides with issue-level detail.

1. **Title and reporting period** — project name, report date, and covered periods.
2. **Executive summary** — overall project RAG, concise progress summary, and the most important stakeholder attention items.
3. **Delivery progress** — Jira issue counts by status and completion progress for the configured issue scope. Show only measures supported by available Jira data; do not imply a baseline or forecast that has not been supplied.
4. **Milestones** — milestone name, baseline/forecast dates when provided, status, and concise commentary.
5. **Accomplishments** — completed outcomes from the two-week lookback, sourced from Jira and/or the workbook.
6. **Next two weeks** — planned outcomes and target dates from the workbook and Jira where available.
7. **Risks, issues, and blockers** — impact, owner, mitigation/next action, and whether stakeholder attention is needed, when supplied.
8. **Decisions and stakeholder asks** — decision or help needed, requested party, and needed-by date, when supplied.

The generator should omit empty optional sections or clearly indicate that no items were provided, rather than inventing content. An appendix or slide-level issue list is not required for the initial version.

## 5. RAG policy

Use the following agreed starting policy:

- **Green:** Milestones are on plan and there is no unresolved critical blocker.
- **Amber:** A milestone is forecast to slip by up to two weeks, or a material issue needs attention.
- **Red:** A key milestone is forecast to slip by more than two weeks, a critical path is blocked, or a major target has been missed.

Apply the policy to individual milestones using the dates, status, and blocker information provided. Overall project RAG should be the most severe milestone RAG, elevated to Red when a project-level critical-path blocker or missed major target is recorded. Do not infer a Green status from missing data: if the inputs are insufficient to assess RAG, display **Unknown / not assessed** and identify the missing information.

## 6. Data sources and rules

### 6.1 Jira

- Use Jira's REST API with read access to the configured project and board.
- Configure the Jira base URL, board identifier/name, project key, and JQL at setup time. The default project key is `SAMPLE_PROJECT`; the board and base URL are not yet known.
- JQL must select Stories and Bugs in the intended project/board scope. Keep the query configurable; do not assume the previous dashboard requirements' board or filters apply.
- Use Jira status and status category to calculate issue counts and completion. Treat the standard **Done** status category as completed.
- Use Jira resolution/transition timestamps when available to identify work completed during the lookback window. If Jira data does not establish a completion date, do not claim the issue was completed in that period.
- Use available issue summaries, keys, status, assignee, and due dates for concise progress and plan details. Include a Jira issue link for traceability where useful.
- Story points, capacity, budget, and other measures are not confirmed inputs. Do not present them unless a field/source and calculation are explicitly configured.

### 6.2 Excel workbook

Create an implementation-time `.xlsx` template in the project root. The default expected workbook name should be documented in the template and generator usage instructions. Use separate, clearly named sheets with header rows:

- **Milestones:** `Name`, `Baseline Date`, `Forecast Date`, `Status`, `Commentary`, `Owner`
- **Accomplishments:** `Description`, `Completed Date`, `Related Jira Key`, `Outcome`
- **Plan:** `Description`, `Target Date`, `Owner`, `Related Jira Key`, `Dependency`
- **Risks and Issues:** `Type` (Risk or Issue), `Description`, `Impact`, `Owner`, `Mitigation or Next Action`, `Status`, `Stakeholder Attention` (Yes/No), `Needed By`
- **Blockers and Asks:** `Blocker`, `Impact`, `Help or Decision Needed`, `Requested From`, `Needed By`, `Status`
- **Decisions:** `Decision Needed or Made`, `Context`, `Owner`, `Needed By`, `Status`

Sheet names and headers should be documented and validated. The generator should report workbook, sheet, or required-column errors clearly and identify invalid row values; it must not silently drop malformed content. Optional cells may be blank. Workbook location should be configurable, defaulting to the project root.

## 7. Configuration and security

- Configure Jira URL, board, JQL, and token using local configuration suitable for the Windows run environment.
- The user mentioned an API token stored in `.env`; confirm the token type supported by their Jira Data Center instance during implementation. Do not assume Jira Cloud authentication behavior.
- Keep `.env` local and untracked; never include token values in source control, the generated deck, logs, or error messages. Provide a placeholder-only example configuration if useful.
- Request only the Jira permissions needed to read the selected project, issues, board, and relevant issue history.
- Respect Jira authorization failures explicitly; do not substitute partial or success-shaped data without telling the user.

## 8. Output and presentation

- Save the generated `.pptx` in the project root.
- Use a concise, professional default layout, readable text, accessible contrast, and restrained charts/tables.
- Include the report date and covered date ranges in the deck.
- Use a predictable filename containing the project key and report date; exact naming convention can be settled during implementation.
- Do not overwrite an existing report without an explicit, documented rerun behavior. This behavior needs to be selected before implementation.

## 9. Errors and operational behavior

- Validate configuration, Jira connectivity/authorization, JQL results, workbook existence/structure, and output write access before or during generation.
- Show actionable errors for invalid configuration, failed Jira requests, malformed workbook data, and PowerPoint write failures.
- Clearly distinguish unavailable data from zero values.
- Do not silently omit Jira/workbook failures or fabricate status, dates, risks, decisions, or accomplishments.
- Generation is on demand; no scheduled job or automatic polling is in scope.

## 10. Acceptance criteria

1. On a Windows machine, a user can configure a Jira Data Center connection and generate a `.pptx` on demand.
2. The report date is the most recent Monday using `Asia/Kolkata`, and both 14-day windows follow the definitions in Section 3.
3. Jira data is limited to the configured project/board/JQL and Stories/Bugs scope, and unauthorized data is not exposed.
4. The deck includes progress, overall and milestone RAG, accomplishments, upcoming work, and provided decisions/risks/issues/blockers/asks.
5. RAG follows Section 5 and is marked unknown rather than presumed Green when evidence is insufficient.
6. The Excel template covers the specified input categories, and invalid workbook structure or data produces a clear error.
7. The deck is concise, saved in the project root, and suitable for Delivery Manager review before distribution.
8. Secrets are not committed, displayed, or copied into report output.

## 11. Setup-time decisions and assumptions

- Jira base URL, board identifier/name, and final JQL remain to be supplied.
- Jira Data Center token type and its supported authentication mechanism remain to be confirmed.
- Exact workbook filename and whether the generator should prompt for a different workbook path remain to be decided; default is a workbook in the project root.
- Output filename convention and rerun/overwrite behavior remain to be decided.
- Issue status counts are the initial Jira progress measure. Story-point, capacity, and budget reporting are excluded until their data and definitions are confirmed.
- A simple local command-line run is the recommended initial interaction, but the exact invocation/interface has not yet been confirmed.
