# Module 12 Completion Report

## Instruction File

- Filename: `instructions/use-jql-constructor.agent.md`

~~~text
# JQL Constructor

Use `tools/JQL_constructor.py` when you need to combine multiple JQL
conditions into one query. It joins the supplied conditions with `AND` and
parenthesizes each condition so grouped expressions such as `OR` keep their
meaning.

Run it from the project root and pass each condition as a separate quoted
command-line argument:

```powershell
python tools\JQL_constructor.py "project = SAMPLE_PROJECT" "issuetype in (Story, Bug)" "status = Open OR status = 'In Progress'"
```

The script prints the combined query to standard output. It does not validate
JQL syntax, add board/project/type restrictions automatically, or execute the
query against Jira. Include the intended scope in the supplied conditions and
review the generated query before using it.
~~~

- Filename: `instructions/use-sprint-velocity.agent.md`

~~~text
# Sprint Velocity

Use `tools/sprint_velocity.py` when you need to calculate a sprint's completed
story-point velocity from Jira sprint JSON.

Run it from the project root and supply the sprint number:

```powershell
python tools\sprint_velocity.py 12
```

By default, the script reads `jira_sprint_sample.json`. To use another Jira
sprint JSON export, provide its path with `--data`:

```powershell
python tools\sprint_velocity.py 12 --data path\to\sprint.json
```

Velocity is the sum of valid, non-negative Story Points for Stories and Bugs
in the selected sprint whose Jira status category is `done`. Other issue
types, unfinished work, and issues without an estimate do not contribute. The
input must include the sprint name and ID, the configured `storyPointsField`,
and the issues list. If `pagination.total` indicates that more issues exist
than are included, the script rejects the incomplete data. Its sprint name
must identify the requested number (for example, `Sprint 12`).

The script reads local JSON only; it does not connect to Jira. It reports an
error if the requested sprint does not match the data or if the issue data is
incomplete or malformed.
~~~

## Script File

- Filename: `tools/JQL_constructor.py`
- Language: Python

~~~python
import argparse


def build_jql(conditions: list[str]) -> str:
    clauses = [condition.strip() for condition in conditions]
    if not clauses or any(not clause for clause in clauses):
        raise ValueError("provide one or more non-empty JQL conditions")
    return " AND ".join(f"({clause})" for clause in clauses)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Combine JQL conditions with AND."
    )
    parser.add_argument(
        "conditions",
        nargs="+",
        help="JQL conditions to combine; quote conditions containing spaces",
    )
    args = parser.parse_args(argv)

    try:
        print(build_jql(args.conditions))
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
~~~

- Filename: `tools/sprint_velocity.py`
- Language: Python

~~~python
import argparse
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

DEFAULT_DATA = Path(__file__).resolve().parents[1] / "jira_sprint_sample.json"


def positive_integer(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def sprint_number(name: str) -> int:
    match = re.search(r"\bsprint\s+(\d+)\b", name, re.IGNORECASE)
    if match is None:
        raise ValueError(f"sprint name does not contain a sprint number: {name!r}")
    return int(match.group(1))


def calculate_velocity(data: dict[str, Any], requested_number: int) -> Decimal:
    sprint = data.get("sprint")
    if not isinstance(sprint, dict):
        raise TypeError("input data must contain sprint metadata")

    name = sprint.get("name")
    if not isinstance(name, str):
        raise TypeError("sprint metadata must contain a sprint name")
    if sprint_number(name) != requested_number:
        raise ValueError(
            f"input contains {name!r}, not Sprint {requested_number}"
        )

    sprint_id = sprint.get("id")
    field_id = data.get("storyPointsField")
    if sprint_id is None:
        raise ValueError("sprint metadata must contain an ID")
    if not isinstance(field_id, str) or not field_id:
        raise ValueError("input data must identify the Story Points field")

    issues = data.get("issues")
    if not isinstance(issues, list):
        raise TypeError("input data must contain an issues list")
    pagination = data.get("pagination")
    if isinstance(pagination, dict):
        total = pagination.get("total")
        if isinstance(total, int) and total > len(issues):
            raise ValueError(
                f"input contains {len(issues)} of {total} issues; "
                "velocity cannot be calculated from incomplete data"
            )

    total_points = Decimal(0)
    for issue in issues:
        if not isinstance(issue, dict) or not isinstance(issue.get("fields"), dict):
            raise TypeError("each issue must contain a fields object")
        fields = issue["fields"]
        issue_sprint = fields.get("sprint")
        if not isinstance(issue_sprint, dict):
            raise TypeError("each issue must identify its sprint")
        if issue_sprint.get("id") != sprint_id:
            continue

        issue_type = fields.get("issuetype")
        status = fields.get("status")
        if not isinstance(issue_type, dict) or not isinstance(status, dict):
            raise TypeError("each issue must contain its type and status")
        if issue_type.get("name") not in {"Story", "Bug"}:
            continue
        status_category = status.get("statusCategory")
        if not isinstance(status_category, dict):
            raise TypeError("each issue status must contain a status category")
        if status_category.get("key") != "done":
            continue

        value = fields.get(field_id)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("Story Points values must be non-negative numbers")
        try:
            points = Decimal(str(value))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("Story Points values must be non-negative numbers") from exc
        if not points.is_finite() or points < 0:
            raise ValueError("Story Points values must be non-negative numbers")
        total_points += points

    return total_points


def load_data(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"input file is not valid JSON: {path}") from exc
    if not isinstance(data, dict):
        raise TypeError("input JSON must be an object")
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Calculate sprint velocity from Jira sprint JSON."
    )
    parser.add_argument("sprint_number", type=positive_integer)
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA,
        help="Jira sprint JSON file (default: jira_sprint_sample.json)",
    )
    args = parser.parse_args(argv)

    try:
        velocity = calculate_velocity(load_data(args.data), args.sprint_number)
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Sprint {args.sprint_number} velocity: {velocity:g} story points")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
~~~

## Script Execution Output

Command: `.venv\Scripts\python.exe tools\JQL_constructor.py --help`

~~~text
usage: JQL_constructor.py [-h] conditions [conditions ...]

Combine JQL conditions with AND.

positional arguments:
  conditions  JQL conditions to combine; quote conditions containing spaces

options:
  -h, --help  show this help message and exit
~~~

Command: `.venv\Scripts\python.exe tools\sprint_velocity.py --help`

~~~text
usage: sprint_velocity.py [-h] [--data DATA] sprint_number

Calculate sprint velocity from Jira sprint JSON.

positional arguments:
  sprint_number

options:
  -h, --help     show this help message and exit
  --data DATA    Jira sprint JSON file (default: jira_sprint_sample.json)
~~~
