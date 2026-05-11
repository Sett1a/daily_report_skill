from __future__ import annotations

from daily_report.report_model import DailyReport


def build_report(
    target_date: str,
    session_summaries: list,
    git_summaries: list,
    warnings: list[str],
) -> DailyReport:
    del session_summaries
    del git_summaries
    return DailyReport(target_date=target_date, warnings=list(warnings))
