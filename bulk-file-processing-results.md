# Bulk Instruction SRP Validation Results

Reviewed **7** instruction files under `instructions/` (including nested folders and the validator file).

## Method

A PowerShell script enumerated every `*.agent.md` file, verified each file was non-empty, had exactly one top-level heading, and had body content after its title. Each file's complete contents were reviewed against the SRP rules in `instructions/validate-instructions.agent.md`. The structural checks are automated; the SRP verdicts below are content-based assessments, since structure alone cannot establish semantic scope cohesion.

## Results

| Instruction file | Lines | Title | Primary intent (trigger/action/result) | Supporting sections | Structural checks | SRP | Evidence |
|---|---:|---|---|---|---|---|---|
| `instructions/calculate-compound-interest.agent.md` | 36 | Compound Interest Calculation Instructions | Calculate compound interest and present the final amount and interest earned. | Input conversion, command invocation, and output formatting support the calculation. | PASS | PASS | Input conversion, command invocation, and output formatting support the calculation. |
| `instructions/create-status-report.agent.md` | 9 | Weekly Status Report Instructions | Write a concise weekly team status report with the requested sections. | Section order, bullet-only style, line limit, and tone support the report deliverable. | PASS | PASS | Section order, bullet-only style, line limit, and tone support the report deliverable. |
| `instructions/jira-sprint-summary.agent.md` | 43 | Jira Sprint Summary Instructions | Fetch and summarize the selected Jira sprint as a concise, traceable Markdown report. | Input format, processing steps, output format, and constraints all support the single summary workflow. | PASS | PASS | Input format, processing steps, output format, and constraints all support the single summary workflow. |
| `instructions/main.agent.md` | 17 | Instructions Catalog | Route readers to the focused instruction matching their request; catalog entries and keywords support discovery. | The file has one cataloging/routing purpose. | PASS | PASS | The file has one cataloging/routing purpose. Its multiple entries point readers to separate focused instruction files rather than combining their workflows. |
| `instructions/use-jql-constructor.agent.md` | 19 | JQL Constructor | Combine supplied JQL conditions into one parenthesized query. | Invocation example, limitations, and review guidance support query construction. | PASS | PASS | Invocation example, limitations, and review guidance support query construction. |
| `instructions/use-sprint-velocity.agent.md` | 30 | Sprint Velocity | Calculate completed Story Point velocity for the requested sprint from local JSON. | Input selection, validation rules, and error behavior support the calculation. | PASS | PASS | Input selection, validation rules, and error behavior support the calculation. |
| `instructions/validate-instructions.agent.md` | 31 | Instruction Single Responsibility Validator | Assess instruction files for SRP and produce a consolidated evidence-based result. | Validation rules and scripted inventory/check/report steps support the audit. | PASS | PASS | Validation rules and scripted inventory/check/report steps support the audit. |

## Summary

- **PASS:** 7
- **NEEDS SPLIT:** 0
- **REVIEW:** 0
- No instruction file requires splitting based on the reviewed scope. Supporting validation, examples, formatting rules, or multiple workflow steps were treated as part of a single responsibility when they served the same user outcome.
