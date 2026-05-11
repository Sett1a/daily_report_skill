from pathlib import Path

from daily_report.session_parser import parse_transcript


def test_parse_transcript_skips_invalid_json_lines(tmp_path: Path):
    transcript = tmp_path / "session.jsonl"
    transcript.write_text('{"event":"ok"}\nnot-json\n{"event":"ok2"}\n', encoding="utf-8")
    parsed = parse_transcript(transcript)
    assert [event.payload["event"] for event in parsed.events] == ["ok", "ok2"]
    assert len(parsed.warnings) == 1
