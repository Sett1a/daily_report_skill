from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path


@dataclass
class TranscriptEvent:
    payload: dict


@dataclass
class ParsedTranscript:
    events: list[TranscriptEvent] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_transcript(path: Path) -> ParsedTranscript:
    parsed = ParsedTranscript()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            parsed.warnings.append(f"{path}:{line_number}: invalid json")
            continue
        parsed.events.append(TranscriptEvent(payload=payload))
    return parsed
