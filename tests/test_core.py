from datetime import UTC, date, datetime

import pytest
from openpyxl import Workbook
from pptx import Presentation

from jira_status_report.config import JiraConfig
from jira_status_report.jira_client import JiraClient
from jira_status_report.report import (
    generate_report,
    milestone_rag,
    overall_rag,
    reporting_periods,
)
from jira_status_report.workbook import SHEETS, read_workbook


def test_reporting_periods_uses_most_recent_local_monday():
    report_date, start, end = reporting_periods(
        datetime.fromisoformat("2026-12-31T16:00:00+05:30")
    )
    assert report_date == date(2026, 12, 28)
    assert start == date(2026, 12, 14)
    assert end == date(2027, 1, 11)


def test_reporting_periods_handles_monday_and_timezone_rollover():
    monday = datetime.fromisoformat("2026-12-28T09:00:00+05:30")
    rollover = datetime(2026, 12, 27, 20, 0, tzinfo=UTC)

    assert reporting_periods(monday) == (
        date(2026, 12, 28), date(2026, 12, 14), date(2027, 1, 11)
    )
    assert reporting_periods(rollover) == (
        date(2026, 12, 28), date(2026, 12, 14), date(2027, 1, 11)
    )


def test_milestone_rag_requires_evidence_and_checks_slip_threshold():
    assert milestone_rag({"Name": "Release"}) == "Unknown / not assessed"
    assert milestone_rag({
        "Name": "Release",
        "Baseline Date": date(2026, 1, 1),
        "Forecast Date": date(2026, 1, 15),
        "Status": "On track",
    }) == "Amber"
    assert milestone_rag({
        "Name": "Release",
        "Baseline Date": date(2026, 1, 1),
        "Forecast Date": date(2026, 1, 16),
        "Status": "On track",
    }) == "Red"


def test_overall_rag_covers_green_attention_blockers_and_missed_targets():
    on_plan = {
        "Name": "Release",
        "Baseline Date": date(2026, 1, 1),
        "Forecast Date": date(2026, 1, 1),
        "Status": "On track",
    }
    assert overall_rag([on_plan], []) == "Green"
    assert overall_rag(
        [on_plan],
        [],
        [{"Type": "Issue", "Stakeholder Attention": "Yes", "Status": "Open"}],
    ) == "Amber"
    assert overall_rag(
        [on_plan],
        [{"Blocker": "Dependency blocked", "Status": "Open"}],
    ) == "Amber"
    assert overall_rag(
        [on_plan],
        [{"Blocker": "Missed major target", "Status": "Open"}],
    ) == "Red"
    assert overall_rag(
        [on_plan],
        [{"Blocker": "Critical path blocked", "Status": "Resolved"}],
        [{"Type": "Issue", "Stakeholder Attention": "Yes", "Status": "Closed"}],
    ) == "Green"


def test_overall_rag_does_not_assume_green_without_milestones():
    assert overall_rag([], []) == "Unknown / not assessed"


def test_overall_rag_escalates_explicit_critical_path_blocker():
    assert overall_rag(
        [],
        [{"Blocker": "Critical path blocked", "Status": "Open"}],
    ) == "Red"


def test_jira_query_is_limited_to_board_project_and_issue_types():
    class Response:
        ok = True

        def __init__(self, body):
            self.body = body

        def json(self):
            return self.body

    class Session:
        def __init__(self):
            self.headers = {}
            self.auth = None
            self.calls = []

        def get(self, url, params=None, timeout=None, allow_redirects=True):
            self.calls.append((url, params))
            if "configuration" in url:
                return Response({"filter": {"id": 42}})
            return Response({"issues": [], "total": 0})

    session = Session()
    config = JiraConfig(
        "https://jira.example.com", "7", "SAMPLE_PROJECT",
        "project = SAMPLE_PROJECT", "bearer", "secret",
    )
    JiraClient(config, session).fetch_issues()
    query = session.calls[1][1]["jql"]
    assert "filter = 42" in query
    assert "project = SAMPLE_PROJECT" in query
    assert "issuetype in (Story, Bug)" in query


def test_workbook_reports_invalid_enum_row(tmp_path):
    path = tmp_path / "inputs.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Milestones"
    for index, (name, headers) in enumerate(SHEETS.items()):
        current = sheet if index == 0 else workbook.create_sheet(name)
        current.append(headers)
    workbook["Risks and Issues"].append(
        ["Concern", "Description", None, None, None, None, None, None]
    )
    workbook.save(path)

    with pytest.raises(ValueError, match="Type.*must be Risk or Issue"):
        read_workbook(path)


def test_report_generates_readable_deck_and_refuses_overwrite(tmp_path):
    output = tmp_path / "status.pptx"
    workbook_data = {sheet: [] for sheet in SHEETS}
    generate_report(
        "SAMPLE_PROJECT",
        "https://jira.example.com",
        [],
        workbook_data,
        output,
        date(2026, 12, 28),
        date(2026, 12, 14),
        date(2027, 1, 11),
    )
    presentation = Presentation(output)
    text = "\n".join(
        shape.text
        for slide in presentation.slides
        for shape in slide.shapes
        if shape.has_text_frame
    )
    assert "Unknown / not assessed" in text
    assert "2026-12-28" not in text
    with pytest.raises(FileExistsError, match="never overwritten"):
        generate_report(
            "SAMPLE_PROJECT",
            "https://jira.example.com",
            [],
            workbook_data,
            output,
            date(2026, 12, 28),
            date(2026, 12, 14),
            date(2027, 1, 11),
        )


def test_report_includes_only_windowed_accomplishments_and_plans(tmp_path):
    report_date = date(2026, 12, 28)
    lookback_start = date(2026, 12, 14)
    plan_end = date(2027, 1, 11)
    workbook_data = {sheet: [] for sheet in SHEETS}
    workbook_data["Accomplishments"] = [
    {"Description": label, "Completed Date": completed}
    for label, completed in [
        ("Before lookback", date(2026, 12, 13)),
        ("Lookback start", lookback_start),
        ("Before report date", date(2026, 12, 27)),
        ("At report date", report_date),
    ]
    ]
    workbook_data["Plan"] = [
    {"Description": label, "Target Date": target}
    for label, target in [
        ("Outside plan start", date(2026, 12, 27)),
        ("Plan start", report_date),
        ("Before plan end", date(2027, 1, 10)),
        ("At plan end", plan_end),
    ]
    ]
    issues = [
    {
        "key": "PROJ-1",
        "fields": {
            "summary": "Jira lookback work",
            "status": {"statusCategory": {"key": "done"}},
            "resolutiondate": "2026-12-14T08:00:00.000+0000",
        },
    },
    {
        "key": "PROJ-2",
        "fields": {
            "summary": "No completion evidence",
            "status": {"statusCategory": {"key": "done"}},
            "resolutiondate": None,
        },
    },
    {
        "key": "PROJ-3",
        "fields": {
            "summary": "Jira plan start",
            "duedate": "2026-12-28",
        },
    },
    {
        "key": "PROJ-4",
        "fields": {
            "summary": "Jira plan end",
            "duedate": "2027-01-11",
        },
    },
    ]
    output = tmp_path / "windows.pptx"

    generate_report(
    "SAMPLE_PROJECT",
    "https://jira.example.com",
    issues,
    workbook_data,
    output,
    report_date,
    lookback_start,
    plan_end,
    )
    presentation = Presentation(output)
    slide_text = [
    "\n".join(
        shape.text for shape in slide.shapes if shape.has_text_frame
    )
    for slide in presentation.slides
    ]
    accomplishment_slide = next(text for text in slide_text if "Lookback start" in text)
    plan_slide = next(text for text in slide_text if "Plan start" in text)

    assert "Before lookback" not in accomplishment_slide
    assert "Lookback start" in accomplishment_slide
    assert "Before report date" in accomplishment_slide
    assert "At report date" not in accomplishment_slide
    assert "PROJ-1" in accomplishment_slide
    assert "PROJ-2" not in accomplishment_slide
    assert "Outside plan start" not in plan_slide
    assert "Plan start" in plan_slide
    assert "Before plan end" in plan_slide
    assert "At plan end" not in plan_slide
    assert "PROJ-3" in plan_slide
    assert "PROJ-4" not in plan_slide
