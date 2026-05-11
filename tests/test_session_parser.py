from datetime import date
from pathlib import Path

from daily_report.session_parser import event_is_on_date
from daily_report.session_parser import parse_transcript


def test_parse_transcript_skips_invalid_json_lines(tmp_path: Path):
    transcript = tmp_path / "session.jsonl"
    transcript.write_text('{"event":"ok"}\nnot-json\n{"event":"ok2"}\n', encoding="utf-8")
    parsed = parse_transcript(transcript)
    assert [event.payload["event"] for event in parsed.events] == ["ok", "ok2"]
    assert len(parsed.warnings) == 1


def test_event_is_on_date_accepts_matching_utc_day():
    payload = {"timestamp": "2026-05-11T08:00:00Z"}
    assert event_is_on_date(payload, date(2026, 5, 11)) is True
