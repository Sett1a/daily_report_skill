from __future__ import annotations

from pathlib import Path


def extract_project_paths(sessions: list[dict]) -> list[Path]:
    paths = {
        Path(event["payload"]["cwd"])
        for session in sessions
        for event in session["events"]
        if event["payload"].get("cwd")
    }
    return sorted(paths)
