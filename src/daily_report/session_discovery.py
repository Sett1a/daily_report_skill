from __future__ import annotations

from datetime import date
from pathlib import Path


def discover_transcript_files(root: Path, target_date: date | None) -> list[Path]:
    del target_date
    return sorted((root / "projects").glob("*/*.jsonl"))
