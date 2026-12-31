import argparse
from pathlib import Path

from .config import JiraConfig
from .jira_client import JiraClient
from .report import generate_report, reporting_periods
from .workbook import read_workbook


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate the weekly Jira stakeholder status PowerPoint."
    )
    parser.add_argument(
        "--workbook",
        type=Path,
        default=Path.cwd() / "project_inputs.xlsx",
        help="Input workbook (default: project_inputs.xlsx in the current directory).",
    )
    args = parser.parse_args()

    try:
        config = JiraConfig.from_environment()
        workbook_data = read_workbook(args.workbook)
        issues = JiraClient(config).fetch_issues()
        report_date, lookback_start, plan_end = reporting_periods()
        output = Path.cwd() / (
            f"{config.project_key}_stakeholder_status_{report_date:%Y-%m-%d}.pptx"
        )
        generate_report(
            config.project_key,
            config.base_url,
            issues,
            workbook_data,
            output,
            report_date,
            lookback_start,
            plan_end,
        )
    except (FileNotFoundError, ValueError, RuntimeError, FileExistsError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(f"Report created: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
