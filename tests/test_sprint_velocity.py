import json
from decimal import Decimal
from pathlib import Path

import pytest

from tools.sprint_velocity import calculate_velocity, main

FIXTURE = Path(__file__).resolve().parents[1] / "jira_sprint_sample.json"


def test_velocity_sums_done_story_and_bug_points_for_requested_sprint():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    assert calculate_velocity(data, 12) == Decimal(8)


def test_velocity_rejects_a_different_sprint_number():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    with pytest.raises(ValueError, match="not Sprint 11"):
        calculate_velocity(data, 11)


def test_cli_accepts_sprint_number_and_uses_default_fixture(capsys):
    assert main(["12"]) == 0
    assert capsys.readouterr().out == "Sprint 12 velocity: 8 story points\n"
