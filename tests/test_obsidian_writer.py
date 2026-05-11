from daily_report.obsidian_writer import replace_generated_section


def test_replace_generated_section_preserves_manual_content():
    original = """# 2026-05-11 日报

<!-- DAILY_REPORT_SKILL:START -->
old
<!-- DAILY_REPORT_SKILL:END -->

## 手工补充
mine
"""
    updated = replace_generated_section(original, "new")
    assert "new" in updated
    assert "mine" in updated
