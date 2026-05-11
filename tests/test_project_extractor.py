from pathlib import Path

from daily_report.project_extractor import extract_project_paths


def test_extract_project_paths_deduplicates_cwd_values():
    sessions = [
        {"events": [{"payload": {"cwd": "C:/repo-a"}}]},
        {"events": [{"payload": {"cwd": "C:/repo-a"}}, {"payload": {"cwd": "C:/repo-b"}}]},
    ]
    paths = extract_project_paths(sessions)
    assert paths == [Path("C:/repo-a"), Path("C:/repo-b")]
