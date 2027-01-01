# QA Report

**Application:** Jira Delivery Insights  
**Date:** 2027-01-01  
**Test type:** Manual browser smoke test in Chrome

## Summary

The main page loads and the API liveness endpoint responds. The workbook
template endpoint returned a successful Excel attachment response. The
application is not fully ready because PostgreSQL is unavailable; the UI
reports this and the readiness endpoint returns 503.

## Pages visited

| Page | Result |
| --- | --- |
| `/` — main delivery workspace | Loaded in Chrome. This is the only main page exposed by the current UI. The sprint dashboard and stakeholder report are informational cards, not separate routes. |

A full-page screenshot of the main page was captured in the browser session.

## Elements and flows tested

- **Delivery Insights** home link: visible.
- **Sprint dashboard** card: visible, marked “Integration setup required.”
- **Stakeholder report** card: visible, marked “Integration setup required.”
- **Download workbook template** link: clicked.
- **Buttons and forms:** none are present on the main page.
- **Service status:** displayed “Unavailable” with a database-not-initialized message.
- **Footer privacy statement:** visible.

### Template download

The browser requested `/api/reports/template`. It returned **200 OK** with
`Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`,
`Content-Disposition: attachment; filename="delivery-insights-template.xlsx"`,
and a reported content length of 10,694 bytes. The API log also recorded HTTP
200. DevTools marked the download navigation `ERR_ABORTED` after receiving the
200 response, and the response body was no longer available there; the
downloaded workbook's contents were not independently verified.

## Bugs and errors found

| Finding | Severity | Evidence / status |
| --- | --- | --- |
| PostgreSQL is unavailable, so application readiness fails. | High — blocks ready state and database-dependent functionality | `GET /api/health/ready` returned 503; the UI displayed “Unavailable.” Docker Compose startup stalled while the Docker daemon did not respond. No database migrations were applied. |
| Favicon is missing. | Low — cosmetic | `/favicon.ico` returned 404 and appeared as a console resource error. |

No JavaScript runtime exceptions or console warnings were observed. The two
console errors corresponded to the favicon 404 and readiness 503.

## Fixes applied

No application code fixes were made during this session. The client and API
development servers were started, but the database could not be started.

## Current status

- Client: available at `http://127.0.0.1:5173`.
- API liveness: `GET /api/health/live` returned 200.
- API readiness: `GET /api/health/ready` returned 503 because PostgreSQL is
  unavailable.
- Workbook template route: returned HTTP 200 with Excel attachment headers;
  workbook contents were not verified.
- Overall: **partially operational; database-dependent readiness is blocked**.
