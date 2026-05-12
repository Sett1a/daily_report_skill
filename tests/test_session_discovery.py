from pathlib import Path

from daily_report.session_discovery import discover_transcript_files


def test_discover_transcript_files_returns_jsonl_files(tmp_path: Path):
    transcript = tmp_path / "projects" / "demo" / "abc.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text("{}", encoding="utf-8")
    files = discover_transcript_files(tmp_path, target_date=None)
    assert files == [transcript]


def test_discover_transcript_files_accepts_projects_directory_directly(tmp_path: Path):
    projects_root = tmp_path / "projects"
    transcript = projects_root / "demo" / "abc.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text("{}", encoding="utf-8")
    files = discover_transcript_files(projects_root, target_date=None)
    assert files == [transcript]
