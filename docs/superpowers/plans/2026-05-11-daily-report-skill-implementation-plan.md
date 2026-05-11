# Daily Report Skill Implementation Plan

> **For agentic workers:** REQUIRED: Use $subagent-driven-development (if subagents available) or $executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a manual Claude Code callable skill that reads Claude Code session transcripts and related Git activity, then writes one concise daily report into an Obsidian `日报/` directory.

**Architecture:** The implementation uses a thin Claude Code skill wrapper over a local Python runner CLI. The runner is split into focused modules for config loading, transcript discovery, project extraction, Git evidence collection, report rendering, and Obsidian output so that report templates can change later without changing the collectors.

**Tech Stack:** Python 3, pytest, standard library `json`, `pathlib`, `subprocess`, Markdown templates, Obsidian CLI

---

## File Structure

### Create

- `README.md`: project overview, setup, and manual usage
- `SKILL.md`: Claude Code skill entry points and workflow instructions
- `pyproject.toml`: Python project metadata, CLI entry point, test config
- `src/daily_report/__init__.py`: package marker
- `src/daily_report/cli.py`: command-line entry point
- `src/daily_report/config.py`: config model and loader
- `src/daily_report/session_discovery.py`: Claude config root resolution and transcript file selection
- `src/daily_report/session_parser.py`: JSONL transcript parsing and date filtering
- `src/daily_report/project_extractor.py`: project path extraction and de-duplication
- `src/daily_report/git_collector.py`: Git activity discovery and summarization
- `src/daily_report/report_model.py`: normalized report data structures
- `src/daily_report/report_builder.py`: combine session and Git evidence into one report model
- `src/daily_report/renderers/__init__.py`: renderer package marker
- `src/daily_report/renderers/simple_daily_report.py`: concise Markdown renderer
- `src/daily_report/obsidian_writer.py`: generated-block replacement and file writes
- `src/daily_report/runner.py`: orchestration pipeline
- `templates/simple-daily-report.md`: default Markdown template
- `examples/sample-session.jsonl`: transcript fixture for local inspection
- `examples/sample-report.md`: sample rendered output
- `tests/conftest.py`: shared test fixtures
- `tests/test_config.py`: config loading tests
- `tests/test_session_discovery.py`: transcript discovery tests
- `tests/test_session_parser.py`: JSONL parsing tests
- `tests/test_project_extractor.py`: project extraction tests
- `tests/test_git_collector.py`: Git summary tests
- `tests/test_renderer.py`: Markdown rendering tests
- `tests/test_obsidian_writer.py`: generated-block replacement tests
- `tests/test_runner.py`: end-to-end pipeline tests

### Notes

- Keep the CLI thin. Business logic belongs in the package modules so tests can call it directly.
- Prefer plain dataclasses for the normalized report model.
- Use filesystem writes for the first implementation and keep Obsidian CLI integration in the skill wrapper unless a specific vault operation requires the CLI.

## Chunk 1: Bootstrap the Python package and CLI skeleton

### Task 1: Initialize the repository for tracked work

**Files:**
- Create: `.gitignore`

- [ ] **Step 1: Write the initial ignore file**

```gitignore
__pycache__/
.pytest_cache/
.venv/
dist/
build/
*.pyc
```

- [ ] **Step 2: Initialize the Git repository**

Run: `git init`
Expected: Git reports that an empty repository was initialized in `C:\Users\rog\Desktop\daily_report_skill`

- [ ] **Step 3: Verify repository status**

Run: `git status -sb`
Expected: `## No commits yet on ...` and `.gitignore` listed as untracked

- [ ] **Step 4: Commit the bootstrap file**

```bash
git add .gitignore
git commit -m "chore: initialize repository"
```

### Task 2: Create project metadata and installable CLI entry point

**Files:**
- Create: `pyproject.toml`
- Create: `src/daily_report/__init__.py`
- Create: `src/daily_report/cli.py`
- Test: `tests/test_runner.py`

- [ ] **Step 1: Write the failing CLI smoke test**

```python
from daily_report.cli import build_parser


def test_build_parser_accepts_generate_today():
    parser = build_parser()
    args = parser.parse_args(["generate", "--today"])
    assert args.command == "generate"
    assert args.today is True
```

- [ ] **Step 2: Run the smoke test to verify it fails**

Run: `pytest tests/test_runner.py::test_build_parser_accepts_generate_today -v`
Expected: FAIL because the package or parser does not exist yet

- [ ] **Step 3: Write minimal package and parser code**

```python
import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daily-report")
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--today", action="store_true")
    generate.add_argument("--date")
    return parser
```

- [ ] **Step 4: Add project metadata and console script**

```toml
[project]
name = "daily-report-skill"
version = "0.1.0"
requires-python = ">=3.11"

[project.scripts]
daily-report = "daily_report.cli:main"
```

- [ ] **Step 5: Run the smoke test to verify it passes**

Run: `pytest tests/test_runner.py::test_build_parser_accepts_generate_today -v`
Expected: PASS

- [ ] **Step 6: Commit the CLI skeleton**

```bash
git add pyproject.toml src/daily_report/__init__.py src/daily_report/cli.py tests/test_runner.py
git commit -m "feat: add python package skeleton"
```

## Chunk 2: Add configuration loading and validated command inputs

### Task 3: Add config loading for Claude and Obsidian paths

**Files:**
- Create: `src/daily_report/config.py`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write the failing config loader test**

```python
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
```

- [ ] **Step 2: Run the config test to verify it fails**

Run: `pytest tests/test_config.py::test_load_config_reads_report_directory -v`
Expected: FAIL because `load_config` does not exist yet

- [ ] **Step 3: Implement typed config loading**

```python
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class ObsidianConfig:
    vault: str
    daily_report_dir: str
```

- [ ] **Step 4: Run the config test to verify it passes**

Run: `pytest tests/test_config.py::test_load_config_reads_report_directory -v`
Expected: PASS

- [ ] **Step 5: Commit config loading**

```bash
git add src/daily_report/config.py tests/test_config.py
git commit -m "feat: add configuration loader"
```

### Task 4: Validate CLI date inputs

**Files:**
- Modify: `src/daily_report/cli.py`
- Test: `tests/test_runner.py`

- [ ] **Step 1: Write the failing validation test**

```python
import pytest

from daily_report.cli import parse_args


def test_parse_args_rejects_missing_date_or_today():
    with pytest.raises(SystemExit):
        parse_args(["generate"])
```

- [ ] **Step 2: Run the validation test to verify it fails**

Run: `pytest tests/test_runner.py::test_parse_args_rejects_missing_date_or_today -v`
Expected: FAIL because the parser currently accepts an incomplete command

- [ ] **Step 3: Implement mutual validation logic**

```python
def parse_args(argv: list[str]):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "generate" and not args.today and not args.date:
        parser.error("one of --today or --date is required")
    return args
```

- [ ] **Step 4: Run the validation test to verify it passes**

Run: `pytest tests/test_runner.py::test_parse_args_rejects_missing_date_or_today -v`
Expected: PASS

- [ ] **Step 5: Commit CLI validation**

```bash
git add src/daily_report/cli.py tests/test_runner.py
git commit -m "feat: validate CLI date inputs"
```

## Chunk 3: Discover and parse Claude Code transcripts

### Task 5: Resolve the Claude transcript root and list candidate files

**Files:**
- Create: `src/daily_report/session_discovery.py`
- Test: `tests/test_session_discovery.py`

- [ ] **Step 1: Write the failing discovery test**

```python
from pathlib import Path

from daily_report.session_discovery import discover_transcript_files


def test_discover_transcript_files_returns_jsonl_files(tmp_path: Path):
    transcript = tmp_path / "projects" / "demo" / "abc.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text("{}", encoding="utf-8")
    files = discover_transcript_files(tmp_path, target_date=None)
    assert files == [transcript]
```

- [ ] **Step 2: Run the discovery test to verify it fails**

Run: `pytest tests/test_session_discovery.py::test_discover_transcript_files_returns_jsonl_files -v`
Expected: FAIL because discovery code does not exist yet

- [ ] **Step 3: Implement transcript discovery**

```python
def discover_transcript_files(root: Path, target_date):
    return sorted((root / "projects").glob("*/*.jsonl"))
```

- [ ] **Step 4: Run the discovery test to verify it passes**

Run: `pytest tests/test_session_discovery.py::test_discover_transcript_files_returns_jsonl_files -v`
Expected: PASS

- [ ] **Step 5: Commit transcript discovery**

```bash
git add src/daily_report/session_discovery.py tests/test_session_discovery.py
git commit -m "feat: discover Claude transcripts"
```

### Task 6: Parse JSONL transcript lines with malformed-line tolerance

**Files:**
- Create: `src/daily_report/session_parser.py`
- Test: `tests/test_session_parser.py`
- Test: `examples/sample-session.jsonl`

- [ ] **Step 1: Write the failing parser test**

```python
from pathlib import Path

from daily_report.session_parser import parse_transcript


def test_parse_transcript_skips_invalid_json_lines(tmp_path: Path):
    transcript = tmp_path / "session.jsonl"
    transcript.write_text('{"event":"ok"}\nnot-json\n{"event":"ok2"}\n', encoding="utf-8")
    parsed = parse_transcript(transcript)
    assert [event.payload["event"] for event in parsed.events] == ["ok", "ok2"]
    assert len(parsed.warnings) == 1
```

- [ ] **Step 2: Run the parser test to verify it fails**

Run: `pytest tests/test_session_parser.py::test_parse_transcript_skips_invalid_json_lines -v`
Expected: FAIL because parser code does not exist yet

- [ ] **Step 3: Implement transcript parsing and warning capture**

```python
import json


def parse_transcript(path):
    events = []
    warnings = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            warnings.append(f"{path}:{line_number}: invalid json")
            continue
        events.append(TranscriptEvent(payload=payload))
```

- [ ] **Step 4: Run the parser test to verify it passes**

Run: `pytest tests/test_session_parser.py::test_parse_transcript_skips_invalid_json_lines -v`
Expected: PASS

- [ ] **Step 5: Add a representative sample transcript fixture**

```json
{"timestamp":"2026-05-11T08:00:00Z","cwd":"C:/Users/rog/Desktop/demo","type":"message"}
{"timestamp":"2026-05-11T08:05:00Z","cwd":"C:/Users/rog/Desktop/demo","type":"tool_use"}
```

- [ ] **Step 6: Commit transcript parsing**

```bash
git add src/daily_report/session_parser.py tests/test_session_parser.py examples/sample-session.jsonl
git commit -m "feat: parse Claude transcript jsonl"
```

### Task 7: Filter transcript activity by target date

**Files:**
- Modify: `src/daily_report/session_parser.py`
- Test: `tests/test_session_parser.py`

- [ ] **Step 1: Write the failing date filter test**

```python
from datetime import date

from daily_report.session_parser import event_is_on_date


def test_event_is_on_date_accepts_matching_utc_day():
    payload = {"timestamp": "2026-05-11T08:00:00Z"}
    assert event_is_on_date(payload, date(2026, 5, 11)) is True
```

- [ ] **Step 2: Run the date filter test to verify it fails**

Run: `pytest tests/test_session_parser.py::test_event_is_on_date_accepts_matching_utc_day -v`
Expected: FAIL because date filtering is not implemented yet

- [ ] **Step 3: Implement target-date matching helper**

```python
from datetime import date, datetime


def event_is_on_date(payload: dict, target_date: date) -> bool:
    timestamp = datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00"))
    return timestamp.date() == target_date
```

- [ ] **Step 4: Run the date filter test to verify it passes**

Run: `pytest tests/test_session_parser.py::test_event_is_on_date_accepts_matching_utc_day -v`
Expected: PASS

- [ ] **Step 5: Commit date filtering**

```bash
git add src/daily_report/session_parser.py tests/test_session_parser.py
git commit -m "feat: filter transcript events by date"
```

## Chunk 4: Extract project paths and summarize Git evidence

### Task 8: Extract and de-duplicate project paths from parsed sessions

**Files:**
- Create: `src/daily_report/project_extractor.py`
- Test: `tests/test_project_extractor.py`

- [ ] **Step 1: Write the failing project extraction test**

```python
from pathlib import Path

from daily_report.project_extractor import extract_project_paths


def test_extract_project_paths_deduplicates_cwd_values():
    sessions = [
        {"events": [{"payload": {"cwd": "C:/repo-a"}}]},
        {"events": [{"payload": {"cwd": "C:/repo-a"}}, {"payload": {"cwd": "C:/repo-b"}}]},
    ]
    paths = extract_project_paths(sessions)
    assert paths == [Path("C:/repo-a"), Path("C:/repo-b")]
```

- [ ] **Step 2: Run the project extraction test to verify it fails**

Run: `pytest tests/test_project_extractor.py::test_extract_project_paths_deduplicates_cwd_values -v`
Expected: FAIL because extractor code does not exist yet

- [ ] **Step 3: Implement project path extraction**

```python
from pathlib import Path


def extract_project_paths(sessions):
    paths = {Path(event["payload"]["cwd"]) for session in sessions for event in session["events"] if event["payload"].get("cwd")}
    return sorted(paths)
```

- [ ] **Step 4: Run the project extraction test to verify it passes**

Run: `pytest tests/test_project_extractor.py::test_extract_project_paths_deduplicates_cwd_values -v`
Expected: PASS

- [ ] **Step 5: Commit project extraction**

```bash
git add src/daily_report/project_extractor.py tests/test_project_extractor.py
git commit -m "feat: extract project paths from sessions"
```

### Task 9: Collect per-project Git summaries

**Files:**
- Create: `src/daily_report/git_collector.py`
- Test: `tests/test_git_collector.py`

- [ ] **Step 1: Write the failing Git summary test**

```python
from pathlib import Path

from daily_report.git_collector import summarize_git_activity


def test_summarize_git_activity_reports_non_repo(tmp_path: Path):
    summary = summarize_git_activity(tmp_path, target_date="2026-05-11")
    assert summary.is_git_repo is False
```

- [ ] **Step 2: Run the Git summary test to verify it fails**

Run: `pytest tests/test_git_collector.py::test_summarize_git_activity_reports_non_repo -v`
Expected: FAIL because collector code does not exist yet

- [ ] **Step 3: Implement Git repository detection and summary shape**

```python
import subprocess


def summarize_git_activity(project_path, target_date):
    result = subprocess.run(
        ["git", "-C", str(project_path), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return GitActivitySummary(project_path=project_path, is_git_repo=False, commits=[])
```

- [ ] **Step 4: Add commit collection for the target date**

```python
["git", "-C", str(project_path), "log", "--since=2026-05-11T00:00:00", "--until=2026-05-11T23:59:59", "--pretty=%H%x1f%s"]
```

- [ ] **Step 5: Run the Git collector tests to verify they pass**

Run: `pytest tests/test_git_collector.py -v`
Expected: PASS

- [ ] **Step 6: Commit Git collection**

```bash
git add src/daily_report/git_collector.py tests/test_git_collector.py
git commit -m "feat: collect Git activity summaries"
```

## Chunk 5: Build the normalized report model and renderer

### Task 10: Define the normalized report model

**Files:**
- Create: `src/daily_report/report_model.py`
- Create: `src/daily_report/report_builder.py`
- Test: `tests/test_runner.py`

- [ ] **Step 1: Write the failing report model builder test**

```python
from daily_report.report_builder import build_report


def test_build_report_includes_projects_and_warnings():
    report = build_report(target_date="2026-05-11", session_summaries=[], git_summaries=[], warnings=["bad file"])
    assert report.target_date == "2026-05-11"
    assert report.warnings == ["bad file"]
```

- [ ] **Step 2: Run the builder test to verify it fails**

Run: `pytest tests/test_runner.py::test_build_report_includes_projects_and_warnings -v`
Expected: FAIL because the report model does not exist yet

- [ ] **Step 3: Implement dataclasses for the report model**

```python
from dataclasses import dataclass, field


@dataclass
class DailyReport:
    target_date: str
    completed_items: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
```

- [ ] **Step 4: Implement a minimal builder**

```python
def build_report(target_date, session_summaries, git_summaries, warnings):
    return DailyReport(target_date=target_date, warnings=list(warnings))
```

- [ ] **Step 5: Run the builder test to verify it passes**

Run: `pytest tests/test_runner.py::test_build_report_includes_projects_and_warnings -v`
Expected: PASS

- [ ] **Step 6: Commit the report model**

```bash
git add src/daily_report/report_model.py src/daily_report/report_builder.py tests/test_runner.py
git commit -m "feat: add normalized report model"
```

### Task 11: Render the concise Markdown report

**Files:**
- Create: `src/daily_report/renderers/__init__.py`
- Create: `src/daily_report/renderers/simple_daily_report.py`
- Create: `templates/simple-daily-report.md`
- Create: `examples/sample-report.md`
- Test: `tests/test_renderer.py`

- [ ] **Step 1: Write the failing renderer test**

```python
from daily_report.report_model import DailyReport
from daily_report.renderers.simple_daily_report import render_simple_daily_report


def test_render_simple_daily_report_includes_generated_markers():
    report = DailyReport(target_date="2026-05-11")
    markdown = render_simple_daily_report(report)
    assert "<!-- DAILY_REPORT_SKILL:START -->" in markdown
    assert "## 今日完成" in markdown
```

- [ ] **Step 2: Run the renderer test to verify it fails**

Run: `pytest tests/test_renderer.py::test_render_simple_daily_report_includes_generated_markers -v`
Expected: FAIL because renderer code does not exist yet

- [ ] **Step 3: Implement the first Markdown renderer**

```python
def render_simple_daily_report(report):
    return f"""# {report.target_date} 日报

<!-- DAILY_REPORT_SKILL:START -->

## 今日完成
- 暂无记录

## 产出结果
- 暂无记录

## 问题与阻塞
- 暂无记录

## 明日计划
- 暂无记录

<!-- DAILY_REPORT_SKILL:END -->

## 手工补充
"""
```

- [ ] **Step 4: Save a template and example output**

```md
# {{ target_date }} 日报
```

- [ ] **Step 5: Run the renderer tests to verify they pass**

Run: `pytest tests/test_renderer.py -v`
Expected: PASS

- [ ] **Step 6: Commit the renderer**

```bash
git add src/daily_report/renderers/__init__.py src/daily_report/renderers/simple_daily_report.py templates/simple-daily-report.md examples/sample-report.md tests/test_renderer.py
git commit -m "feat: render concise daily reports"
```

## Chunk 6: Write Obsidian output safely and orchestrate the full pipeline

### Task 12: Replace only the generated block on re-run

**Files:**
- Create: `src/daily_report/obsidian_writer.py`
- Test: `tests/test_obsidian_writer.py`

- [ ] **Step 1: Write the failing replacement test**

```python
from daily_report.obsidian_writer import replace_generated_section


def test_replace_generated_section_preserves_manual_content():
    original = "# 2026-05-11 日报\n\n<!-- DAILY_REPORT_SKILL:START -->\nold\n<!-- DAILY_REPORT_SKILL:END -->\n\n## 手工补充\nmine\n"
    updated = replace_generated_section(original, "new")
    assert "new" in updated
    assert "mine" in updated
```

- [ ] **Step 2: Run the replacement test to verify it fails**

Run: `pytest tests/test_obsidian_writer.py::test_replace_generated_section_preserves_manual_content -v`
Expected: FAIL because writer code does not exist yet

- [ ] **Step 3: Implement generated block replacement**

```python
START = "<!-- DAILY_REPORT_SKILL:START -->"
END = "<!-- DAILY_REPORT_SKILL:END -->"
```

- [ ] **Step 4: Add file write behavior for new or existing reports**

```python
def write_report(report_path, rendered_markdown):
    if report_path.exists():
        existing = report_path.read_text(encoding="utf-8")
        report_path.write_text(replace_generated_section(existing, rendered_markdown), encoding="utf-8")
    else:
        report_path.write_text(rendered_markdown, encoding="utf-8")
```

- [ ] **Step 5: Run the writer tests to verify they pass**

Run: `pytest tests/test_obsidian_writer.py -v`
Expected: PASS

- [ ] **Step 6: Commit the writer**

```bash
git add src/daily_report/obsidian_writer.py tests/test_obsidian_writer.py
git commit -m "feat: write Obsidian reports safely"
```

### Task 13: Wire the orchestration runner

**Files:**
- Create: `src/daily_report/runner.py`
- Modify: `src/daily_report/cli.py`
- Test: `tests/test_runner.py`

- [ ] **Step 1: Write the failing runner integration test**

```python
from pathlib import Path

from daily_report.runner import run_generate


def test_run_generate_creates_report_file(tmp_path: Path):
    result = run_generate(...)
    assert result.report_path.exists()
```

- [ ] **Step 2: Run the runner test to verify it fails**

Run: `pytest tests/test_runner.py::test_run_generate_creates_report_file -v`
Expected: FAIL because orchestration is not implemented yet

- [ ] **Step 3: Implement the pipeline in `runner.py`**

```python
def run_generate(config, target_date):
    transcripts = discover_transcript_files(...)
    parsed_sessions = [...]
    project_paths = extract_project_paths(parsed_sessions)
    git_summaries = [...]
    report = build_report(...)
    markdown = render_simple_daily_report(report)
    report_path = write_report(...)
    return RunResult(report_path=report_path, warnings=report.warnings)
```

- [ ] **Step 4: Connect the CLI `generate` command to the runner**

```python
def main(argv=None):
    args = parse_args(argv)
    if args.command == "generate":
        result = run_generate(...)
        print(result.report_path)
```

- [ ] **Step 5: Run the targeted integration tests**

Run: `pytest tests/test_runner.py -v`
Expected: PASS

- [ ] **Step 6: Commit the orchestration layer**

```bash
git add src/daily_report/runner.py src/daily_report/cli.py tests/test_runner.py
git commit -m "feat: wire daily report generation pipeline"
```

## Chunk 7: Add the Claude Code skill wrapper and project documentation

### Task 14: Write the skill contract

**Files:**
- Create: `SKILL.md`

- [ ] **Step 1: Draft the skill entry points**

```md
# Daily Report Skill

## Supported requests

- Generate today's daily report
- Re-run a daily report for a specific date
```

- [ ] **Step 2: Define the execution flow**

```md
1. Parse the user's requested date or default to today.
2. Run `daily-report generate --today` or `daily-report generate --date YYYY-MM-DD`.
3. Summarize the output path and any warnings.
```

- [ ] **Step 3: Review the skill for alignment with the spec**

Run: `Get-Content SKILL.md`
Expected: The file mentions manual invocation only and matches the two supported flows

- [ ] **Step 4: Commit the skill contract**

```bash
git add SKILL.md
git commit -m "feat: add Claude Code skill wrapper"
```

### Task 15: Add usage documentation and setup notes

**Files:**
- Create: `README.md`

- [ ] **Step 1: Draft the setup section**

```md
## Setup

1. Install Python 3.11+
2. Install the package in editable mode
3. Create the config file
4. Ensure Obsidian CLI can access the target vault
```

- [ ] **Step 2: Draft the usage section**

```md
## Usage

daily-report generate --today
daily-report generate --date 2026-05-11
```

- [ ] **Step 3: Draft the architecture summary**

```md
## Architecture

The skill wrapper delegates to a Python runner that discovers Claude Code transcripts, extracts project paths, gathers Git activity, and writes a Markdown report to Obsidian.
```

- [ ] **Step 4: Review the README**

Run: `Get-Content README.md`
Expected: Setup and usage are both present and match the CLI contract

- [ ] **Step 5: Commit the documentation**

```bash
git add README.md
git commit -m "docs: add setup and usage guide"
```

## Chunk 8: Run full verification and capture sample artifacts

### Task 16: Run the complete automated test suite

**Files:**
- Test: `tests/test_config.py`
- Test: `tests/test_session_discovery.py`
- Test: `tests/test_session_parser.py`
- Test: `tests/test_project_extractor.py`
- Test: `tests/test_git_collector.py`
- Test: `tests/test_renderer.py`
- Test: `tests/test_obsidian_writer.py`
- Test: `tests/test_runner.py`

- [ ] **Step 1: Run the full test suite**

Run: `pytest -v`
Expected: PASS across all tests

- [ ] **Step 2: Fix any failing tests before proceeding**

Run: `pytest -v`
Expected: PASS after fixes

- [ ] **Step 3: Commit the green test state**

```bash
git add .
git commit -m "test: verify daily report skill end to end"
```

### Task 17: Produce a manual sample output for review

**Files:**
- Modify: `examples/sample-report.md`

- [ ] **Step 1: Run the CLI against a controlled fixture config**

Run: `daily-report generate --date 2026-05-11`
Expected: A report file path is printed and a Markdown report is created

- [ ] **Step 2: Copy the rendered structure into the example artifact**

```md
# 2026-05-11 日报
```

- [ ] **Step 3: Review the example output manually**

Run: `Get-Content examples/sample-report.md`
Expected: The report shows the generated block markers and concise sections

- [ ] **Step 4: Commit the sample artifact**

```bash
git add examples/sample-report.md
git commit -m "docs: add sample rendered report"
```

## Implementation Notes

- Prefer UTF-8 reads and writes because the default report directory and headings include Chinese text.
- Keep session parsing tolerant of unknown event shapes. Ignore unrecognized fields unless they are needed for the report.
- Favor pure functions for parsing, extraction, rendering, and block replacement so unit tests stay small.
- Avoid adding scheduling code in this first implementation.
- If transcript project-path metadata is inconsistent, add a fallback pass that inspects multiple common keys before expanding the parser surface.

## Manual Review Checklist

- Confirm the config file can point to a non-default Claude config root.
- Confirm re-running the same day preserves manual notes outside the generated block.
- Confirm a no-session day still produces a valid Markdown report.
- Confirm a non-Git project discovered from transcripts does not crash the run.
- Confirm the skill wording only promises manual invocation.
