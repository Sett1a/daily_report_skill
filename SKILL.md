---
name: daily-report
description: Generate a daily report by reading Claude Code session transcripts from C:/Users/rog/.claude/projects and combining them with Git activity, then write the report into Obsidian.
---

# Daily Report Skill

Use this skill when the user asks to:

- 生成今日日报
- 生成某一天的日报
- 补跑日报
- 根据 Claude Code 会话生成日报
- 写入 Obsidian 日报

## Default assumptions

- Default Claude Code transcript root: `C:/Users/rog/.claude/projects`
- Report output directory inside the vault: `日报`
- Manual invocation only. Do not schedule anything.
- Prefer executing the skill for the user. Do not tell the user to run commands unless blocked.

## Required behavior

When this skill is invoked, the model should execute the workflow, not just explain it.

1. Determine the target date:
   - If the user specified a date, use it.
   - Otherwise use today.
2. Prefer an existing `config.json` in the project root if present.
3. If `config.json` does not exist, create a temporary config file in the workspace for this run.
4. For the Claude transcript path, default to:

```json
"claude": {
  "config_dir": "C:/Users/rog/.claude/projects"
}
```

5. For the Obsidian vault path:
   - Use the path from an existing config if available.
   - If the vault path cannot be reliably determined, ask the user one concise question for the vault path.
6. Run the local CLI instead of narrating the steps:
   - today:
     `.\.venv\Scripts\daily-report generate --today --config <config-path>`
   - specific date:
     `.\.venv\Scripts\daily-report generate --date YYYY-MM-DD --config <config-path>`
7. Verify that the report file was created.
8. Read the generated Markdown file and summarize the result back to the user with the report path.

## Environment bootstrap

If the local runner is not available yet, prepare it automatically:

1. Create the virtual environment if `.venv` does not exist:
   `python -m venv .venv`
2. Install the project in editable mode:
   `.\.venv\Scripts\python -m pip install -e .`

## Output contract

After execution, report:

- the date used
- the generated Markdown file path
- whether the report was created or updated
- a short summary of what the report contains

## Fallbacks and constraints

- This skill is manual only in v1. It does not schedule itself.
- Claude Code transcripts are expected under `C:/Users/rog/.claude/projects`.
- Terminal output may display Chinese text incorrectly on Windows PowerShell. Trust the UTF-8 Markdown file contents over garbled console rendering.
- If there are no sessions for today and the user asks for a historical test run, run the requested historical date directly.
- Do not stop at “here is the command.” Execute the command when the environment allows it.
