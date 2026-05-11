# Daily Report Skill Design

Date: 2026-05-11

## Goal

Build a Claude Code callable skill that generates one global daily report per day by combining:

- Claude Code session transcripts from the local machine
- Git activity from projects referenced by those sessions

The generated report should be written to an Obsidian vault under a dedicated `日报/` directory.

The first version is intentionally manual. The user runs the skill on demand instead of using a scheduler.

## Scope

### In scope

- Generate one report for `today`
- Re-run for a specific date
- Discover the day's projects from Claude Code session data
- Collect Git evidence from those projects
- Produce a concise status-style daily report
- Write one Markdown note per day into Obsidian
- Preserve room for later report format changes

### Out of scope for v1

- Automatic scheduling
- Weekly or monthly reports
- Full historical indexing database
- Reading arbitrary work logs outside Claude Code sessions and Git
- Multi-destination publishing

## User Decisions Captured

- Report granularity: one global report per day
- Trigger mode: manual only
- Obsidian destination: dedicated `日报/` directory
- Project discovery: infer project paths from that day's Claude Code sessions
- Report style: concise summary format
- Future-proofing: report format must remain easy to change

## Recommended Approach

Use a two-layer design:

1. A Claude Code skill that handles the user-facing workflow
2. A local runner CLI that performs discovery, collection, normalization, rendering, and writing

This keeps the complex logic testable and stable while preserving a natural Claude Code invocation flow.

## Alternatives Considered

### Option 1: Lightweight file-driven pipeline

Read Claude Code session JSONL files directly, derive project paths, collect Git evidence, and render a Markdown report.

Why recommended:

- Matches Claude Code's documented local session storage model
- Minimal moving parts
- Easy to implement first
- Easy to evolve later by swapping renderer templates

### Option 2: Indexed local database

Persist sessions, projects, commits, and reports into SQLite before rendering.

Why not for v1:

- Better for long-term search and analytics
- Adds complexity before the report format is stable

### Option 3: Obsidian-centric implementation

Drive more of the workflow directly from the Obsidian layer.

Why not for v1:

- Couples data collection and note management too tightly
- Makes later reuse outside Obsidian harder

## Claude Code Session Research

Claude Code session transcripts are documented as local JSONL files under the Claude configuration directory, typically:

`~/.claude/projects/<project>/<session-id>.jsonl`

If `CLAUDE_CONFIG_DIR` is set, the effective root may differ.

The design assumes transcript discovery is file-based rather than dependent on a private runtime API. This matches official documentation and public tooling patterns.

## Architecture

The system is split into five layers:

1. `Session Discovery`
2. `Project Extraction`
3. `Git Evidence Collection`
4. `Report Composition`
5. `Obsidian Output`

### 1. Session Discovery

Responsibilities:

- Resolve the Claude configuration directory
- Scan transcript files for the target date
- Return the set of candidate sessions active on that date

Inputs:

- `today` or `--date YYYY-MM-DD`
- Optional configured Claude config root

Outputs:

- Parsed session file references and basic metadata

### 2. Project Extraction

Responsibilities:

- Extract project paths referenced by the day's sessions
- De-duplicate projects
- Ignore sessions that do not resolve to a usable project path

Outputs:

- Unique project list for the target date

### 3. Git Evidence Collection

Responsibilities:

- Detect whether each project is a Git repository
- Collect target-date commits
- Capture branch name
- Optionally collect diff stats or uncommitted change summaries

Outputs:

- Per-project Git activity summaries

### 4. Report Composition

Responsibilities:

- Normalize session-derived and Git-derived evidence into one internal report model
- Produce concise daily narrative sections
- Keep content generation independent from Markdown layout

Key design choice:

The report content model must remain stable even if the visual template changes later.

### 5. Obsidian Output

Responsibilities:

- Resolve the target vault and `日报/` directory
- Write `YYYY-MM-DD.md`
- Replace only the generated block during re-runs

## Data Flow

1. User invokes the skill for `today` or a specific date
2. Skill calls the runner CLI
3. Runner scans Claude Code session transcripts for the target date
4. Runner extracts project paths from those sessions
5. Runner collects Git evidence for each discovered project
6. Runner builds a normalized daily report model
7. Runner renders Markdown using the configured template
8. Runner writes the report into Obsidian
9. Skill returns a human-readable summary of the outcome

## Report Format Strategy

The first version uses a concise status-style layout. The default Markdown structure is:

```md
# 2026-05-11 日报

<!-- DAILY_REPORT_SKILL:START -->

## 今日完成
- ...

## 产出结果
- ...

## 问题与阻塞
- ...

## 明日计划
- ...

<!-- DAILY_REPORT_SKILL:END -->

## 手工补充
```

This format is a default profile, not a hard-coded permanent contract.

To preserve future flexibility, rendering should be implemented through:

- a normalized internal report model
- a renderer layer
- one or more templates or profiles

That allows later changes from concise reporting to richer engineering detail without changing the collectors.

## Obsidian Strategy

### Target location

Write one file per day under:

`日报/YYYY-MM-DD.md`

### Write behavior

- Create the file if it does not exist
- On re-run, replace only the generated block between markers
- Preserve any manual notes outside the generated block

This is important for safe re-runs and later format changes.

## Runner CLI Design

The core program should expose a CLI similar to:

```text
daily-report generate --today
daily-report generate --date 2026-05-11
```

The CLI is the stable execution interface. The Claude Code skill becomes a thin orchestration layer on top.

## Skill Boundary

The skill should:

- Accept natural-language requests such as "generate today's report"
- Map those requests to runner parameters
- Execute the runner
- Use Obsidian CLI where appropriate for vault-safe note creation or updates
- Report success, warnings, or failure back to the user

The heavy logic should not live only inside `SKILL.md`.

## Suggested Repository Structure

```text
daily_report_skill/
  SKILL.md
  README.md
  src/
    cli.*
    config.*
    session_discovery.*
    session_parser.*
    project_extractor.*
    git_collector.*
    report_model.*
    renderers/
      simple_daily_report.*
    obsidian_writer.*
  templates/
    simple-daily-report.md
  tests/
  examples/
    sample-session.jsonl
    sample-report.md
  docs/
```

The exact language is intentionally left open for the implementation planning phase.

## Configuration Model

Use a lightweight config file so output locations and templates can change without code changes.

Example:

```json
{
  "obsidian": {
    "vault": "YourVault",
    "daily_report_dir": "日报"
  },
  "claude": {
    "config_dir": "~/.claude"
  },
  "report": {
    "template": "simple-daily-report",
    "overwrite_generated_section": true
  }
}
```

## Error Handling

The design favors partial progress over total failure during collection.

### Hard failures

- Claude Code transcript root cannot be found
- Obsidian write step fails

### Soft failures

- Individual transcript file is malformed
- Individual project path cannot be resolved
- Project is not a Git repository
- Git collection fails for one project

Soft failures should become warnings in the run result and, when useful, short notes in the generated report.

## Re-run Policy

Supported modes:

- `today`
- `date`

Re-run behavior:

- If the target report does not exist, create it
- If it exists, replace only the generated section
- If no Claude Code sessions are found for the target date, still create a report noting that no sessions were detected

Generating an empty-but-valid report is preferred over silently skipping the day because it keeps the daily sequence intact.

## Testing Strategy

The first implementation should cover:

- transcript discovery by date
- JSONL parsing with malformed line tolerance
- project path extraction and de-duplication
- Git collection for active and inactive repositories
- Markdown rendering stability
- generated-block replacement behavior
- Obsidian output path handling

Tests should focus on the core runner, not only the skill wrapper.

## Implementation Order

1. Create the runner CLI skeleton and config loading
2. Implement session discovery and date filtering
3. Implement project extraction and de-duplication
4. Implement Git evidence collection
5. Define the normalized report model
6. Implement the concise report renderer
7. Implement Obsidian writing with generated-block replacement
8. Add the Claude Code skill wrapper
9. Add focused tests and sample fixtures

## Risks and Constraints

- Claude Code session structures may vary over time, so the parser should tolerate unknown event shapes
- Project path extraction may require fallback heuristics if not every session carries the same metadata
- Git evidence alone cannot fully explain intent, so session summaries remain important
- Obsidian integration should avoid destructive full-file overwrites

## Success Criteria

The first version is successful if:

- the user can manually invoke the skill
- the tool generates one Markdown daily report for a target date
- projects are discovered from that day's Claude Code sessions
- Git and session evidence are both reflected in the report
- the report lands in Obsidian under `日报/`
- re-running the same date updates only the generated region
- report formatting can be changed later without rewriting the collectors

## Open Follow-up for Planning

Implementation planning should still decide:

- the implementation language
- the exact Claude session metadata fields to trust first
- whether Obsidian writing is done through raw filesystem writes, Obsidian CLI, or a hybrid
- the exact natural-language contract exposed by `SKILL.md`
