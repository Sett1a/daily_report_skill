from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import subprocess


@dataclass
class GitActivitySummary:
    project_path: Path
    is_git_repo: bool
    branch: str | None = None
    commits: list[str] = field(default_factory=list)


def summarize_git_activity(project_path: Path, target_date: str) -> GitActivitySummary:
    result = subprocess.run(
        ["git", "-C", str(project_path), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return GitActivitySummary(project_path=project_path, is_git_repo=False)

    branch_result = subprocess.run(
        ["git", "-C", str(project_path), "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    log_result = subprocess.run(
        [
            "git",
            "-C",
            str(project_path),
            "log",
            f"--since={target_date}T00:00:00",
            f"--until={target_date}T23:59:59",
            "--pretty=%s",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    commits = [line for line in log_result.stdout.splitlines() if line]
    branch = branch_result.stdout.strip() or None
    return GitActivitySummary(project_path=project_path, is_git_repo=True, branch=branch, commits=commits)
