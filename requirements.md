# Jira Sprint Progress Dashboard — Requirements

## Purpose

Give team members, the Scrum Master/team lead, and managers a clear view of sprint progress for Jira Cloud project `SAMPLE_PROJECT`.

## Platform and access

- Deliver the dashboard as an internal Atlassian Forge Jira dashboard gadget.
- Each viewer accesses Jira using their own account; the gadget must respect that viewer's Jira permissions.
- Use responsive layout, accessible contrast, and no special branding unless specified later.

## Sprint and work-item scope

- Show the active sprint by default.
- Allow users to select past and future sprints.
- Use a Scrum board to determine the sprint list.
- Include Stories and Bugs.
- Use the Jira Story Points field for both issue types.
- Treat issues in Jira's standard **Done** status category as completed.
- Issues without an estimate remain in issue counts and are visibly flagged, but are excluded from story-point totals.

## Dashboard content

- Completed versus remaining story points.
- Issue counts by status.
- A burndown chart.
- The sprint goal.
- Added and removed work after the sprint began.
- A flag/count for unestimated issues.
- Click-through from summary information to the relevant Jira issues.

## Interaction and refresh

- Refresh data when the gadget is opened or manually refreshed.
- Do not automatically poll for updates.
- Keep the default dashboard view concise, with issue-level details available through drill-down.

## Open item

- **Scrum board:** A specific board key/name was not supplied. If the project has multiple boards, provide a board selector in gadget configuration so users can choose which board defines the sprint list.

## Not specified

- No additional branding, accessibility exceptions, or deadline constraints were requested.
