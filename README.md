# Daily Report Skill

Generate a manual daily report by combining Claude Code session transcripts with Git activity from the projects referenced by those sessions.

## Setup

1. Install Python 3.11 or newer.
2. Create a virtual environment:

```powershell
python -m venv .venv
```

3. Install the package in editable mode:

```powershell
.\.venv\Scripts\python -m pip install -e .
.\.venv\Scripts\python -m pip install pytest
```

4. Create a `config.json` file in the project root:

```json
{
  "obsidian": {
    "vault": "C:/path/to/your/vault",
    "daily_report_dir": "日报"
  },
  "claude": {
    "config_dir": "C:/Users/you/.claude/projects"
  }
}
```

5. Ensure the target Obsidian vault path is accessible on disk. The first implementation writes files directly and does not require the Obsidian CLI for normal report generation.

## Usage

Generate today's report:

```powershell
.\.venv\Scripts\daily-report generate --today --config config.json
```

Generate a specific day's report:

```powershell
.\.venv\Scripts\daily-report generate --date 2026-05-11 --config config.json
```

## Architecture

The skill wrapper delegates to a Python runner that:

1. Discovers Claude Code transcript JSONL files
2. Filters transcript events by the target date
3. Extracts project paths from session events
4. Collects Git activity for those projects
5. Renders a concise Markdown report
6. Writes the report to `日报/YYYY-MM-DD.md` in the configured Obsidian vault

## Output behavior

- New reports are created automatically
- Re-runs replace only the machine-generated block
- Manual notes outside that block are preserved
