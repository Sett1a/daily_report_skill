from daily_report.renderers.simple_daily_report import render_simple_daily_report
from daily_report.report_model import DailyReport


def test_render_simple_daily_report_includes_generated_markers():
    report = DailyReport(target_date="2026-05-11")
    markdown = render_simple_daily_report(report)
    assert "<!-- DAILY_REPORT_SKILL:START -->" in markdown
    assert "## 今日完成" in markdown
