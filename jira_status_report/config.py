import os
import re
from dataclasses import dataclass
from urllib.parse import urlparse

from dotenv import load_dotenv


@dataclass(frozen=True)
class JiraConfig:
    base_url: str
    board_id: str
    project_key: str
    jql: str
    auth_type: str
    token: str
    username: str | None = None

    @classmethod
    def from_environment(cls) -> "JiraConfig":
        load_dotenv()
        base_url = os.getenv("JIRA_BASE_URL", "").strip().rstrip("/")
        board_id = os.getenv("JIRA_BOARD_ID", "").strip()
        project_key = os.getenv("JIRA_PROJECT_KEY", "SAMPLE_PROJECT").strip()
        jql = os.getenv(
            "JIRA_JQL",
            f"project = {project_key} AND issuetype in (Story, Bug)",
        ).strip()
        auth_type = os.getenv("JIRA_AUTH_TYPE", "").strip().lower()
        token = os.getenv("JIRA_TOKEN", "")
        username = os.getenv("JIRA_USERNAME", "").strip() or None

        parsed_url = urlparse(base_url)
        if parsed_url.scheme != "https" or not parsed_url.netloc:
            raise ValueError("JIRA_BASE_URL must be an absolute HTTPS URL.")
        if parsed_url.username or parsed_url.password:
            raise ValueError("Do not put Jira credentials in JIRA_BASE_URL.")
        if not board_id:
            raise ValueError("JIRA_BOARD_ID is required.")
        if not project_key:
            raise ValueError("JIRA_PROJECT_KEY must not be empty.")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", project_key):
            raise ValueError("JIRA_PROJECT_KEY contains unsupported characters.")
        if not jql:
            raise ValueError("JIRA_JQL must not be empty.")
        if auth_type not in {"bearer", "basic"}:
            raise ValueError("JIRA_AUTH_TYPE must be 'bearer' or 'basic'.")
        if not token:
            raise ValueError("JIRA_TOKEN is required.")
        if auth_type == "basic" and not username:
            raise ValueError("JIRA_USERNAME is required when JIRA_AUTH_TYPE=basic.")

        return cls(
            base_url=base_url,
            board_id=board_id,
            project_key=project_key,
            jql=jql,
            auth_type=auth_type,
            token=token,
            username=username,
        )
