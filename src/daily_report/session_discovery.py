from __future__ import annotations

from datetime import date
from pathlib import Path


def discover_transcript_files(root: Path, target_date: date | None) -> list[Path]:
    del target_date
    projects_root = root if root.name.lower() == "projects" else root / "projects"
    if not projects_root.exists():
        return []

    transcript_files: list[Path] = []
    for project_dir in projects_root.iterdir():
        if not project_dir.is_dir():
            continue
        transcript_files.extend(sorted(project_dir.glob("*.jsonl")))
    return transcript_files
