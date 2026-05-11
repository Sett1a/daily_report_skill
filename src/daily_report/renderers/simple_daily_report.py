from __future__ import annotations

from daily_report.report_model import DailyReport


def render_simple_daily_report(report: DailyReport) -> str:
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
