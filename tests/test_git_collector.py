from pathlib import Path
import subprocess
import tempfile
from uuid import uuid4

from daily_report.git_collector import summarize_git_activity


def test_summarize_git_activity_reports_non_repo():
    non_repo_root = Path(tempfile.gettempdir()) / f"daily-report-non-repo-{uuid4().hex}"
    non_repo_root.mkdir(parents=True)
    try:
        summary = summarize_git_activity(non_repo_root, target_date="2026-05-11")
        assert summary.is_git_repo is False
    finally:
        non_repo_root.rmdir()


def test_summarize_git_activity_collects_target_date_commit(tmp_path: Path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True, text=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    readme = tmp_path / "README.md"
    readme.write_text("hello", encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=tmp_path, check=True)
    env = {
        "GIT_AUTHOR_DATE": "2026-05-11T10:00:00+00:00",
        "GIT_COMMITTER_DATE": "2026-05-11T10:00:00+00:00",
    }
    subprocess.run(
        ["git", "commit", "-m", "feat: add readme"],
        cwd=tmp_path,
        check=True,
        env=env,
        capture_output=True,
        text=True,
    )

    summary = summarize_git_activity(tmp_path, target_date="2026-05-11")

    assert summary.is_git_repo is True
    assert summary.commits == ["feat: add readme"]
