from pathlib import Path

import pytest

from daily_report.config import AppConfig
from daily_report.config import ClaudeConfig
from daily_report.config import ObsidianConfig
from daily_report.cli import build_parser
from daily_report.cli import main
from daily_report.cli import parse_args
from daily_report.report_builder import build_report
from daily_report.runner import run_generate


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


def test_run_generate_creates_report_file(tmp_path: Path):
    claude_root = tmp_path / "claude"
    transcript = claude_root / "projects" / "demo" / "session.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text(
        '{"timestamp":"2026-05-11T08:00:00Z","cwd":"C:/repo-a","type":"message"}\n',
        encoding="utf-8",
    )
    vault_path = tmp_path / "vault"
    config = AppConfig(
        obsidian=ObsidianConfig(vault=str(vault_path), daily_report_dir="日报"),
        claude=ClaudeConfig(config_dir=str(claude_root)),
    )

    result = run_generate(config, "2026-05-11")

    assert result.report_path.exists()


def test_main_runs_generate_with_config_file(tmp_path: Path):
    claude_root = tmp_path / "claude"
    transcript = claude_root / "projects" / "demo" / "session.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text(
        '{"timestamp":"2026-05-11T08:00:00Z","cwd":"C:/repo-a","type":"message"}\n',
        encoding="utf-8",
    )
    vault_path = tmp_path / "vault"
    config_path = tmp_path / "config.json"
    config_path.write_text(
        (
            "{"
            f'"obsidian":{{"vault":"{vault_path.as_posix()}","daily_report_dir":"日报"}},'
            f'"claude":{{"config_dir":"{claude_root.as_posix()}"}}'
            "}"
        ),
        encoding="utf-8",
    )

    exit_code = main(["generate", "--date", "2026-05-11", "--config", str(config_path)])

    assert exit_code == 0
    assert (vault_path / "日报" / "2026-05-11.md").exists()
