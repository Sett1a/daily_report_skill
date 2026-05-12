from __future__ import annotations

from daily_report.report_model import DailyReport


def render_simple_daily_report(report: DailyReport) -> str:
    completed = _render_list(report.completed_items)
    outputs = _render_list(report.outputs)
    blockers = _render_list(report.blockers)
    next_steps = _render_list(report.next_steps)
    return f"""# {report.target_date} 日报

<!-- DAILY_REPORT_SKILL:START -->

## 今日完成
{completed}

## 产出结果
{outputs}

## 问题与阻塞
{blockers}

## 明日计划
{next_steps}

<!-- DAILY_REPORT_SKILL:END -->

## 手工补充
"""


def _render_list(items: list[str]) -> str:
    if not items:
        return "- 暂无记录"
    return "\n".join(f"- {item}" for item in items)
