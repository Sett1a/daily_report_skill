from pathlib import Path

from daily_report.config import load_config


def test_load_config_reads_report_directory(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(
        '{"obsidian":{"vault":"Work","daily_report_dir":"日报"},"claude":{"config_dir":"~/.claude"}}',
        encoding="utf-8",
    )
    config = load_config(config_file)
    assert config.obsidian.daily_report_dir == "日报"


def test_load_config_accepts_utf8_bom(tmp_path: Path):
    config_file = tmp_path / "config.json"
    config_file.write_text(
        '{"obsidian":{"vault":"Work","daily_report_dir":"日报"},"claude":{"config_dir":"C:/Users/rog/.claude/projects"}}',
        encoding="utf-8-sig",
    )
    config = load_config(config_file)
    assert config.claude.config_dir == "C:/Users/rog/.claude/projects"
