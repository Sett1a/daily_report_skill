---
name: daily-report
description: Generate a manual daily report from Claude Code session transcripts and Git activity, then write it into an Obsidian vault.
---

# Daily Report Skill

## Supported requests

- Generate today's daily report
- Re-run a daily report for a specific date

## Execution flow

1. Parse the user's requested date or default to today.
2. Run `daily-report generate --today` or `daily-report generate --date YYYY-MM-DD`.
3. Summarize the output path and any warnings.

## Notes

- This skill is manual only in v1. It does not schedule itself.
- The runner expects a local config file that points to the Claude transcript root and the target Obsidian vault.
