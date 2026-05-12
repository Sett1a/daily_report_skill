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


def test_build_report_accepts_plain_string_user_content():
    report = build_report(
        target_date="2026-04-16",
        session_summaries=[
            {
                "events": [
                        {
                            "payload": {
                                "type": "user",
                                "message": {"role": "user", "content": "写日报"},
                            }
                        }
                    ]
                }
            ],
        git_summaries=[],
        warnings=[],
    )
    assert "写日报" in report.next_steps


def test_build_report_uses_user_request_when_title_missing():
    report = build_report(
        target_date="2026-04-16",
        session_summaries=[
            {
                "events": [
                    {
                        "payload": {
                            "type": "user",
                            "message": {"role": "user", "content": "写一个加减法python程序"},
                        }
                    }
                ]
            }
        ],
        git_summaries=[],
        warnings=[],
    )
    assert "写一个加减法python程序" in report.completed_items


def test_build_report_ignores_ide_metadata_prompts():
    report = build_report(
        target_date="2026-04-16",
        session_summaries=[
            {
                "events": [
                    {
                        "payload": {
                            "type": "user",
                            "message": {
                                "role": "user",
                                "content": "<ide_opened_file>The user opened a file</ide_opened_file>",
                            },
                        }
                    }
                ]
            }
        ],
        git_summaries=[],
        warnings=[],
    )
    assert report.next_steps == []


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


def test_run_generate_uses_session_content_in_report(tmp_path: Path):
    claude_projects_root = tmp_path / "projects"
    transcript = claude_projects_root / "demo" / "session.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text(
        "\n".join(
            [
                '{"type":"user","timestamp":"2026-04-16T10:40:47.632Z","cwd":"c:\\\\Users\\\\rog\\\\Desktop\\\\Json_Beautify","message":{"role":"user","content":[{"type":"text","text":"写一个加减法python程序"}]}}',
                '{"type":"ai-title","timestamp":"2026-04-16T10:40:48.000Z","aiTitle":"Write Python addition and subtraction program","cwd":"c:\\\\Users\\\\rog\\\\Desktop\\\\Json_Beautify"}',
                '{"type":"user","timestamp":"2026-04-16T10:41:15.070Z","cwd":"c:\\\\Users\\\\rog\\\\Desktop\\\\Json_Beautify","toolUseResult":{"type":"create","filePath":"c:\\\\Users\\\\rog\\\\Desktop\\\\Json_Beautify\\\\calc.py"}}',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    vault_path = tmp_path / "vault"
    config = AppConfig(
        obsidian=ObsidianConfig(vault=str(vault_path), daily_report_dir="日报"),
        claude=ClaudeConfig(config_dir=str(claude_projects_root)),
    )

    result = run_generate(config, "2026-04-16")
    report_text = result.report_path.read_text(encoding="utf-8")

    assert "Write Python addition and subtraction program" in report_text
    assert "calc.py" in report_text
    assert "写一个加减法python程序" in report_text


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
