import pytest

from tools.JQL_constructor import build_jql, main


def test_build_jql_joins_conditions_with_and_and_preserves_grouping():
    assert build_jql([
        "project = SAMPLE_PROJECT",
        "status = Open OR status = 'In Progress'",
    ]) == (
        "(project = SAMPLE_PROJECT) AND "
        "(status = Open OR status = 'In Progress')"
    )


def test_build_jql_rejects_empty_conditions():
    with pytest.raises(ValueError, match="non-empty"):
        build_jql(["project = SAMPLE_PROJECT", "  "])


def test_cli_prints_constructed_query(capsys):
    assert main(["project = SAMPLE_PROJECT", "issuetype = Bug"]) == 0
    assert capsys.readouterr().out == (
        "(project = SAMPLE_PROJECT) AND (issuetype = Bug)\n"
    )
