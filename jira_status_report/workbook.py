from datetime import date, datetime
from pathlib import Path
from typing import Any
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException

SHEETS: dict[str, tuple[str, ...]] = {
    "Milestones": (
        "Name", "Baseline Date", "Forecast Date", "Status", "Commentary", "Owner",
    ),
    "Accomplishments": (
        "Description", "Completed Date", "Related Jira Key", "Outcome",
    ),
    "Plan": (
        "Description", "Target Date", "Owner", "Related Jira Key", "Dependency",
    ),
    "Risks and Issues": (
        "Type", "Description", "Impact", "Owner", "Mitigation or Next Action",
        "Status", "Stakeholder Attention", "Needed By",
    ),
    "Blockers and Asks": (
        "Blocker", "Impact", "Help or Decision Needed", "Requested From",
        "Needed By", "Status",
    ),
    "Decisions": (
        "Decision Needed or Made", "Context", "Owner", "Needed By", "Status",
    ),
}

DATE_COLUMNS = {
    "Milestones": {"Baseline Date", "Forecast Date"},
    "Accomplishments": {"Completed Date"},
    "Plan": {"Target Date"},
    "Risks and Issues": {"Needed By"},
    "Blockers and Asks": {"Needed By"},
    "Decisions": {"Needed By"},
}
REQUIRED_VALUES = {
    "Milestones": {"Name"},
    "Accomplishments": {"Description"},
    "Plan": {"Description"},
    "Risks and Issues": {"Type", "Description"},
    "Blockers and Asks": {"Blocker"},
    "Decisions": {"Decision Needed or Made"},
}


def create_template(path: Path) -> None:
    workbook = Workbook()
    first = workbook.active
    first.title = "Instructions"
    first.append(("Default workbook filename", "project_inputs.xlsx"))
    first.append((
        "Usage",
        (
            "Complete the sheets below. Keep sheet names and column headers unchanged; "
            "optional cells may be blank. Dates should be entered as Excel dates or YYYY-MM-DD."
        ),
    ))
    first.column_dimensions["A"].width = 28
    first.column_dimensions["B"].width = 100
    for sheet_name, headers in SHEETS.items():
        sheet = workbook.create_sheet(sheet_name)
        sheet.append(headers)
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for column in sheet.columns:
            sheet.column_dimensions[column[0].column_letter].width = min(
                max(len(str(cell.value or "")) for cell in column) + 2, 38
            )
    workbook.save(path)


def _date_value(value: Any, sheet: str, row: int, column: str) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError:
            pass
    raise ValueError(
        f"Workbook sheet '{sheet}', row {row}: '{column}' must be a valid date (YYYY-MM-DD)."
    )


def read_workbook(path: Path) -> dict[str, list[dict[str, Any]]]:
    if not path.is_file():
        raise FileNotFoundError(f"Input workbook not found: {path}")
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except (OSError, BadZipFile, InvalidFileException) as exc:
        raise ValueError(f"Could not read input workbook '{path}': {exc}") from exc

    result: dict[str, list[dict[str, Any]]] = {}
    try:
        missing_sheets = [sheet for sheet in SHEETS if sheet not in workbook.sheetnames]
        if missing_sheets:
            raise ValueError(f"Workbook is missing required sheet(s): {', '.join(missing_sheets)}.")
        for sheet_name, expected_headers in SHEETS.items():
            sheet = workbook[sheet_name]
            header_row = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), ())
            headers = [str(value).strip() if value is not None else "" for value in header_row]
            missing_headers = [header for header in expected_headers if header not in headers]
            if missing_headers:
                raise ValueError(
                    f"Workbook sheet '{sheet_name}' is missing required column(s): "
                    f"{', '.join(missing_headers)}."
                )
            positions = {header: headers.index(header) for header in expected_headers}
            rows: list[dict[str, Any]] = []
            for row_number, values in enumerate(
                sheet.iter_rows(min_row=2, values_only=True), start=2
            ):
                record = {header: values[index] if index < len(values) else None
                          for header, index in positions.items()}
                if all(value is None or value == "" for value in record.values()):
                    continue
                for column in DATE_COLUMNS.get(sheet_name, set()):
                    record[column] = _date_value(record[column], sheet_name, row_number, column)
                for column in REQUIRED_VALUES.get(sheet_name, set()):
                    if record[column] is None or not str(record[column]).strip():
                        raise ValueError(
                            f"Workbook sheet '{sheet_name}', row {row_number}: "
                            f"'{column}' is required."
                        )
                if sheet_name == "Risks and Issues":
                    kind = str(record["Type"]).strip().lower()
                    if kind not in {"risk", "issue"}:
                        raise ValueError(
                            f"Workbook sheet '{sheet_name}', row {row_number}: "
                            "'Type' must be Risk or Issue."
                        )
                    record["Type"] = kind.title()
                    attention = record["Stakeholder Attention"]
                    if attention is not None and str(attention).strip().lower() not in {
                        "yes", "no",
                    }:
                        raise ValueError(
                            f"Workbook sheet '{sheet_name}', row {row_number}: "
                            "'Stakeholder Attention' must be Yes or No."
                        )
                    if attention is not None:
                        record["Stakeholder Attention"] = str(attention).strip().title()
                rows.append(record)
            result[sheet_name] = rows
    finally:
        workbook.close()
    return result
