from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from .jira_client import issue_completion_date, issue_counts

TIMEZONE = ZoneInfo("Asia/Kolkata")
RAG_COLORS = {
    "Green": RGBColor(0x2E, 0x7D, 0x32),
    "Amber": RGBColor(0xEF, 0x6C, 0x00),
    "Red": RGBColor(0xC6, 0x28, 0x28),
    "Unknown / not assessed": RGBColor(0x5F, 0x63, 0x68),
}


def reporting_periods(now: datetime | None = None) -> tuple[date, date, date]:
    local_date = (now or datetime.now(TIMEZONE)).astimezone(TIMEZONE).date()
    report_date = local_date - timedelta(days=local_date.weekday())
    return report_date, report_date - timedelta(days=14), report_date + timedelta(days=14)


def milestone_rag(milestone: dict[str, Any]) -> str:
    forecast = milestone.get("Forecast Date")
    baseline = milestone.get("Baseline Date")
    status = str(milestone.get("Status") or "").strip().lower()
    if status in {"red", "critical", "missed", "blocked - critical"}:
        return "Red"
    if forecast and baseline:
        slip_days = (forecast - baseline).days
        if slip_days > 14:
            return "Red"
        if slip_days > 0:
            return "Amber"
    if any(word in status for word in ("critical", "missed")):
        return "Red"
    if any(word in status for word in ("blocked", "at risk", "delayed", "amber")):
        return "Amber"
    if baseline and forecast and status in {
        "green", "on plan", "on track", "complete", "completed", "done",
    }:
        return "Green"
    return "Unknown / not assessed"


def overall_rag(
    milestones: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    risks: list[dict[str, Any]] | None = None,
) -> str:
    rag_values = [milestone_rag(item) for item in milestones]
    if any(value == "Red" for value in rag_values):
        return "Red"
    active_blockers = [
        item for item in blockers
        if str(item.get("Status") or "").strip().lower()
        not in {"resolved", "closed", "done", "complete", "completed"}
    ]
    active_attention_items = [
        item for item in (risks or [])
        if item.get("Stakeholder Attention") == "Yes"
        and str(item.get("Status") or "").strip().lower()
        not in {"resolved", "closed", "done", "complete", "completed"}
    ]
    if any(
        "critical path" in str(item.get("Blocker") or "").lower()
        or "missed major target" in str(item.get("Blocker") or "").lower()
        for item in active_blockers
    ):
        return "Red"
    if active_blockers or active_attention_items:
        return "Amber"
    if not rag_values or any(value == "Unknown / not assessed" for value in rag_values):
        return "Unknown / not assessed"
    if any(value == "Amber" for value in rag_values):
        return "Amber"
    return "Green"


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.strftime("%d %b %Y")
    return str(value).strip()


def _add_bullet(slide: Any, value: str) -> None:
    box = slide.shapes.add_textbox(Inches(0.65), Inches(1.25), Inches(12), Inches(5.8))
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(value.splitlines()):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.level = 0
        paragraph.font.size = Pt(18)
        paragraph.space_after = Pt(10)


def _add_slide(prs: Presentation, title: str, body: str, rag: str | None = None) -> Any:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    heading = slide.shapes.add_textbox(Inches(0.65), Inches(0.35), Inches(12), Inches(0.65))
    paragraph = heading.text_frame.paragraphs[0]
    paragraph.text = title
    paragraph.font.size = Pt(28)
    paragraph.font.bold = True
    paragraph.font.color.rgb = RGBColor(0x17, 0x3A, 0x5E)
    _add_bullet(slide, body)
    if rag:
        tag = slide.shapes.add_textbox(Inches(9.4), Inches(0.45), Inches(3.2), Inches(0.5))
        p = tag.text_frame.paragraphs[0]
        p.text = rag
        p.alignment = PP_ALIGN.RIGHT
        p.font.bold = True
        p.font.size = Pt(18)
        p.font.color.rgb = RAG_COLORS[rag]
    return slide


def _field(issue: dict[str, Any], key: str, default: str = "") -> str:
    fields = issue.get("fields", {})
    value = fields.get(key)
    if isinstance(value, dict):
        return str(value.get("name") or value.get("displayName") or default)
    return _text(value) or default


def _jira_url(base_url: str, issue_key: str) -> str:
    return f"{base_url.rstrip('/')}/browse/{issue_key}"


def generate_report(
    project_key: str,
    base_url: str,
    issues: list[dict[str, Any]],
    workbook_data: dict[str, list[dict[str, Any]]],
    output_path: Path,
    report_date: date,
    lookback_start: date,
    plan_end: date,
) -> None:
    if output_path.exists():
        raise FileExistsError(
            f"Report already exists: {output_path}. Move it or choose another report date "
            "before rerunning; existing reports are never overwritten."
        )

    milestones = workbook_data["Milestones"]
    blockers = workbook_data["Blockers and Asks"]
    risks = workbook_data["Risks and Issues"]
    decisions = workbook_data["Decisions"]
    rag = overall_rag(milestones, blockers, risks)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    title = prs.slides.add_slide(prs.slide_layouts[6])
    title_box = title.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.4))
    p = title_box.text_frame.paragraphs[0]
    p.text = f"{project_key} | Weekly Stakeholder Status"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x17, 0x3A, 0x5E)
    subtitle = title.shapes.add_textbox(Inches(0.8), Inches(3.0), Inches(11.7), Inches(1.4))
    subtitle.text_frame.text = (
        f"Report date: {report_date:%d %b %Y}\n"
        f"Accomplishments: {lookback_start:%d %b %Y} to "
        f"{(report_date - timedelta(days=1)):%d %b %Y}\n"
        f"Plan: {report_date:%d %b %Y} to {(plan_end - timedelta(days=1)):%d %b %Y}"
    )
    for paragraph in subtitle.text_frame.paragraphs:
        paragraph.font.size = Pt(20)

    counts, completed = issue_counts(issues)
    issue_total = len(issues)
    percent = f"{completed / issue_total:.0%}" if issue_total else "Not available (no matching issues)"
    stakeholder_items = [
        f"{item['Type']}: {item['Description']}"
        for item in risks
        if item.get("Stakeholder Attention") == "Yes"
    ] + [
        f"Help/decision needed: {item.get('Help or Decision Needed') or item['Blocker']}"
        for item in blockers
        if str(item.get("Status") or "").strip().lower()
        not in {"resolved", "closed", "done", "complete", "completed"}
    ]
    summary = [
        f"Overall project RAG: {rag}",
        f"Jira scope: {issue_total} issues; {completed} completed ({percent}).",
    ]
    summary.extend(
        [f"Stakeholder attention: {item}" for item in stakeholder_items[:3]]
        or ["No stakeholder asks were provided."]
    )
    _add_slide(prs, "Executive summary", "\n".join(summary), rag)

    status_lines = [f"{status}: {count}" for status, count in sorted(counts.items())]
    _add_slide(
        prs,
        "Delivery progress",
        "\n".join(
            [f"Completed: {completed} of {issue_total} ({percent})"]
            + (status_lines or ["No issues returned for the configured Jira scope."])
        ),
    )

    milestone_lines = []
    for item in milestones:
        milestone_lines.append(
            f"{item['Name']} | {milestone_rag(item)} | "
            f"Baseline: {_text(item.get('Baseline Date')) or 'Not provided'} | "
            f"Forecast: {_text(item.get('Forecast Date')) or 'Not provided'}"
            + (f" | {item['Commentary']}" if item.get("Commentary") else "")
        )
    _add_slide(
        prs,
        "Milestones",
        "\n".join(milestone_lines or ["No milestones were provided."]),
    )

    accomplishments = [
        f"{row['Description']}"
        + (f" — {row['Outcome']}" if row.get("Outcome") else "")
        + (f" ({row['Related Jira Key']})" if row.get("Related Jira Key") else "")
        for row in workbook_data["Accomplishments"]
        if row.get("Completed Date")
        and lookback_start <= row["Completed Date"] < report_date
    ]
    for issue in issues:
        completed_on = issue_completion_date(issue)
        if completed_on and lookback_start <= completed_on < report_date:
            key = _text(issue.get("key"))
            accomplishments.append(
                f"{key}: {_field(issue, 'summary', 'No summary')} "
                f"({_jira_url(base_url, key)})"
            )
    _add_slide(
        prs,
        "Accomplishments",
        "\n".join(accomplishments or ["No accomplishments were recorded in the lookback window."]),
    )

    plans = [
        f"{row['Description']} | Target: {_text(row.get('Target Date')) or 'Not provided'}"
        + (f" | Owner: {row['Owner']}" if row.get("Owner") else "")
        + (f" | Dependency: {row['Dependency']}" if row.get("Dependency") else "")
        for row in workbook_data["Plan"]
        if row.get("Target Date") is None or report_date <= row["Target Date"] < plan_end
    ]
    for issue in issues:
        due_date = _field(issue, "duedate")
        if due_date:
            try:
                parsed_due = date.fromisoformat(due_date)
            except ValueError:
                continue
            if report_date <= parsed_due < plan_end:
                key = _text(issue.get("key"))
                plans.append(
                    f"{key}: {_field(issue, 'summary', 'No summary')} | Target: "
                    f"{parsed_due:%d %b %Y} ({_jira_url(base_url, key)})"
                )
    _add_slide(prs, "Next two weeks", "\n".join(plans or ["No planned work was provided."]))

    risk_lines = [
        f"{item['Type']}: {item['Description']}"
        + (f" | Impact: {item['Impact']}" if item.get("Impact") else "")
        + (f" | Owner: {item['Owner']}" if item.get("Owner") else "")
        + (f" | Next: {item['Mitigation or Next Action']}"
           if item.get("Mitigation or Next Action") else "")
        + (f" | Attention: {item['Stakeholder Attention']}"
           if item.get("Stakeholder Attention") else "")
        for item in risks
    ]
    risk_lines.extend(
        f"Blocker: {item['Blocker']}"
        + (f" | Impact: {item['Impact']}" if item.get("Impact") else "")
        + (f" | Help needed: {item['Help or Decision Needed']}"
           if item.get("Help or Decision Needed") else "")
        for item in blockers
    )
    if risk_lines:
        _add_slide(prs, "Risks, issues and blockers", "\n".join(risk_lines))

    decision_lines = [
        f"{item['Decision Needed or Made']}"
        + (f" | Requested from: {item['Owner']}" if item.get("Owner") else "")
        + (f" | Needed by: {_text(item['Needed By'])}" if item.get("Needed By") else "")
        + (f" | Context: {item['Context']}" if item.get("Context") else "")
        for item in decisions
    ]
    decision_lines.extend(
        f"{item['Help or Decision Needed'] or item['Blocker']}"
        + (f" | Requested from: {item['Requested From']}" if item.get("Requested From") else "")
        + (f" | Needed by: {_text(item['Needed By'])}" if item.get("Needed By") else "")
        for item in blockers
        if item.get("Help or Decision Needed") or item.get("Requested From")
    )
    if decision_lines:
        _add_slide(prs, "Decisions and stakeholder asks", "\n".join(decision_lines))

    try:
        prs.save(output_path)
    except Exception as exc:
        raise RuntimeError(f"Could not write PowerPoint report '{output_path}': {exc}") from exc
