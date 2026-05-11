import pytest

from daily_report.cli import build_parser
from daily_report.cli import parse_args
from daily_report.report_builder import build_report


def test_build_parser_accepts_generate_today():
    parser = build_parser()
    args = parser.parse_args(["generate", "--today"])
    assert args.command == "generate"
    assert args.today is True


def test_parse_args_rejects_missing_date_or_today():
    with pytest.raises(SystemExit):
        parse_args(["generate"])


def test_build_report_includes_projects_and_warnings():
    report = build_report(
        target_date="2026-05-11",
        session_summaries=[],
        git_summaries=[],
        warnings=["bad file"],
    )
    assert report.target_date == "2026-05-11"
    assert report.warnings == ["bad file"]
