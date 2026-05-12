from __future__ import annotations

from pathlib import Path

from daily_report.report_model import DailyReport


def build_report(
    target_date: str,
    session_summaries: list,
    git_summaries: list,
    warnings: list[str],
) -> DailyReport:
    report = DailyReport(target_date=target_date, warnings=list(warnings))

    for session in session_summaries:
        events = session["events"]

        title = _extract_session_title(events)
        user_request = _extract_user_request(events)
        completed_summary = title or user_request
        if completed_summary:
            report.completed_items.append(completed_summary)

        if user_request:
            report.next_steps.append(user_request)

        report.outputs.extend(_extract_file_outputs(events))

    for git_summary in git_summaries:
        if git_summary.commits:
            project_name = Path(git_summary.project_path).name
            report.outputs.extend([f"{project_name}: {commit}" for commit in git_summary.commits])

    if warnings:
        report.blockers.extend(warnings)

    return report


def _extract_session_title(events: list[dict]) -> str | None:
    for event in events:
        payload = event["payload"]
        if payload.get("type") == "ai-title" and payload.get("aiTitle"):
            return payload["aiTitle"]
    return None


def _extract_user_request(events: list[dict]) -> str | None:
    for event in events:
        payload = event["payload"]
        if payload.get("type") != "user":
            continue
        message = payload.get("message") or {}
        if message.get("role") != "user":
            continue
        content = message.get("content", [])
        if isinstance(content, str):
            normalized = _normalize_user_text(content)
            if normalized:
                return normalized
            continue
        for content_block in content:
            if isinstance(content_block, str) and content_block:
                normalized = _normalize_user_text(content_block)
                if normalized:
                    return normalized
            if content_block.get("type") == "text" and content_block.get("text"):
                normalized = _normalize_user_text(content_block["text"])
                if normalized:
                    return normalized
    return None


def _extract_file_outputs(events: list[dict]) -> list[str]:
    outputs: list[str] = []
    for event in events:
        payload = event["payload"]
        tool_result = payload.get("toolUseResult")
        if not tool_result:
            continue
        file_path = tool_result.get("filePath")
        if not file_path:
            continue
        action = tool_result.get("type") or "update"
        action_label = {
            "create": "创建",
            "update": "修改",
            "delete": "删除",
        }.get(action, action)
        outputs.append(f"{action_label}文件: {Path(file_path).name}")
    return outputs


def _normalize_user_text(text: str) -> str | None:
    stripped = text.strip()
    if not stripped:
        return None
    if stripped.startswith("<ide_"):
        return None
    if stripped.lower() in {"hello", "hi"}:
        return None
    if stripped in {"你好", "你好啊", "您好"}:
        return None
    return stripped
