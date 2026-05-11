from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DailyReport:
    target_date: str
    completed_items: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
