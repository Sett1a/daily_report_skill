from __future__ import annotations

from pathlib import Path

START_MARKER = "<!-- DAILY_REPORT_SKILL:START -->"
END_MARKER = "<!-- DAILY_REPORT_SKILL:END -->"


def replace_generated_section(original: str, new_section: str) -> str:
    if START_MARKER not in original or END_MARKER not in original:
        return new_section

    prefix, remainder = original.split(START_MARKER, maxsplit=1)
    _, suffix = remainder.split(END_MARKER, maxsplit=1)
    return f"{prefix}{START_MARKER}\n{new_section}\n{END_MARKER}{suffix}"


def write_report(report_path: Path, rendered_markdown: str) -> Path:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if report_path.exists():
        existing = report_path.read_text(encoding="utf-8")
        start = rendered_markdown.index(START_MARKER) + len(START_MARKER)
        end = rendered_markdown.index(END_MARKER)
        generated_section = rendered_markdown[start:end].strip("\n")
        updated = replace_generated_section(existing, generated_section)
        report_path.write_text(updated, encoding="utf-8")
    else:
        report_path.write_text(rendered_markdown, encoding="utf-8")
    return report_path
