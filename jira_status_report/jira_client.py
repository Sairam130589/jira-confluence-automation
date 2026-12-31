from collections import Counter
from datetime import date
from typing import Any

import requests
from requests.auth import HTTPBasicAuth

from .config import JiraConfig


class JiraResponseError(RuntimeError):
    pass


class JiraClient:
    def __init__(self, config: JiraConfig, session: requests.Session | None = None):
        self.config = config
        self.session = session or requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        if config.auth_type == "bearer":
            self.session.headers["Authorization"] = f"Bearer {config.token}"
        else:
            self.session.auth = HTTPBasicAuth(config.username or "", config.token)

    def _get(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.config.base_url}/{endpoint.lstrip('/')}"
        try:
            response = self.session.get(
                url, params=params, timeout=30, allow_redirects=False
            )
        except requests.RequestException as exc:
            raise RuntimeError(f"Jira request failed for {endpoint}: {exc.__class__.__name__}.") from None
        if not response.ok:
            raise RuntimeError(
                f"Jira request for {endpoint} failed with HTTP {response.status_code}."
            )
        try:
            return response.json()
        except ValueError:
            raise RuntimeError(f"Jira returned invalid JSON for {endpoint}.") from None

    def fetch_issues(self) -> list[dict[str, Any]]:
        board = self._get(f"rest/agile/1.0/board/{self.config.board_id}/configuration")
        filter_id = board.get("filter", {}).get("id")
        if filter_id is None:
            raise RuntimeError("Jira board configuration did not include a filter ID.")

        scoped_jql = (
            f"filter = {int(filter_id)} AND project = {self.config.project_key} "
            f"AND issuetype in (Story, Bug) AND ({self.config.jql})"
        )
        start_at = 0
        issues: list[dict[str, Any]] = []
        while True:
            page = self._get(
                "rest/api/2/search",
                {
                    "jql": scoped_jql,
                    "startAt": start_at,
                    "maxResults": 100,
                    "fields": (
                        "summary,status,issuetype,assignee,duedate,resolutiondate,"
                        "resolution,project"
                    ),
                },
            )
            batch = page.get("issues")
            if not isinstance(batch, list):
                raise JiraResponseError(
                    "Jira search response did not contain an issues list."
                )
            issues.extend(batch)
            start_at += len(batch)
            total = page.get("total")
            if not batch or (isinstance(total, int) and start_at >= total):
                return issues


def issue_completion_date(issue: dict[str, Any]) -> date | None:
    fields = issue.get("fields", {})
    status_category = fields.get("status", {}).get("statusCategory", {}).get("key")
    if status_category != "done":
        return None
    value = fields.get("resolutiondate")
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except (TypeError, ValueError):
        return None


def issue_counts(issues: list[dict[str, Any]]) -> tuple[Counter[str], int]:
    counts: Counter[str] = Counter()
    completed = 0
    for issue in issues:
        fields = issue.get("fields", {})
        status = fields.get("status", {}).get("name") or "Unknown status"
        counts[status] += 1
        if fields.get("status", {}).get("statusCategory", {}).get("key") == "done":
            completed += 1
    return counts, completed
