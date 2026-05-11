import pytest

from daily_report.cli import build_parser
from daily_report.cli import parse_args


def test_build_parser_accepts_generate_today():
    parser = build_parser()
    args = parser.parse_args(["generate", "--today"])
    assert args.command == "generate"
    assert args.today is True


def test_parse_args_rejects_missing_date_or_today():
    with pytest.raises(SystemExit):
        parse_args(["generate"])
