from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from daily_report.config import AppConfig
from daily_report.git_collector import summarize_git_activity
from daily_report.obsidian_writer import write_report
from daily_report.project_extractor import extract_project_paths
from daily_report.report_builder import build_report
from daily_report.renderers.simple_daily_report import render_simple_daily_report
from daily_report.session_discovery import discover_transcript_files
from daily_report.session_parser import event_is_on_date
from daily_report.session_parser import parse_transcript


@dataclass
class RunResult:
    report_path: Path
    warnings: list[str] = field(default_factory=list)


def run_generate(config: AppConfig, target_date: str) -> RunResult:
    target = date.fromisoformat(target_date)
    transcript_files = discover_transcript_files(Path(config.claude.config_dir), target)

    warnings: list[str] = []
    session_summaries: list[dict] = []
    for transcript_file in transcript_files:
        parsed = parse_transcript(transcript_file)
        warnings.extend(parsed.warnings)
        filtered_events = [event for event in parsed.events if event.payload.get("timestamp") and event_is_on_date(event.payload, target)]
        if filtered_events:
            session_summaries.append({"path": transcript_file, "events": [{"payload": event.payload} for event in filtered_events]})

    project_paths = extract_project_paths(session_summaries)
    git_summaries = [summarize_git_activity(project_path, target_date=target_date) for project_path in project_paths]

    report = build_report(target_date=target_date, session_summaries=session_summaries, git_summaries=git_summaries, warnings=warnings)
    markdown = render_simple_daily_report(report)

    report_path = Path(config.obsidian.vault) / config.obsidian.daily_report_dir / f"{target_date}.md"
    write_report(report_path, markdown)
    return RunResult(report_path=report_path, warnings=warnings)
