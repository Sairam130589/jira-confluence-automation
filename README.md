# Jira Stakeholder Status Report Generator

## Development setup (Windows PowerShell)

Python 3.13 is the supported development runtime.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Edit `.env` with your Jira Data Center connection details. Confirm the token
type and supported authentication mechanism with your Jira administrator
before entering credentials. Never commit `.env`.

The default project key and JQL select Stories and Bugs for
`SAMPLE_PROJECT`; configure the board and JQL for your Jira instance.

Runtime dependencies are listed in `requirements.txt`. Development and test
tools are listed in `requirements-dev.txt`.

## Generate a report

Create and fill in `project_inputs.xlsx` in the project root, then configure
`.env` from `.env.example`. Confirm whether your Jira Data Center instance
supports Bearer/PAT or Basic authentication with your Jira administrator and
set `JIRA_AUTH_TYPE` to `bearer` or `basic` accordingly. Basic authentication
also requires `JIRA_USERNAME`. Jira connections require HTTPS. The board ID is
used to scope the configured JQL to that board's saved filter.

Run from the project root:

```powershell
python -m jira_status_report
```

Pass `--workbook path\to\inputs.xlsx` to use a workbook elsewhere. The workbook
must contain the six sheets and headers defined in `project_spec.md`. Reports
are written to the project root as
`<PROJECT_KEY>_stakeholder_status_<YYYY-MM-DD>.pptx`. Existing output files
are never overwritten; move the prior report before retrying the same report
date.

## Calculate sprint velocity

Run `python tools\sprint_velocity.py 12` to calculate the completed Story and
Bug story points for Sprint 12 from `jira_sprint_sample.json`. Pass
`--data path\to\sprint.json` to use another Jira sprint JSON export. The input
must identify its sprint number and Story Points field.
