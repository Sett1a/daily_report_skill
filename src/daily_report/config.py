from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class ObsidianConfig:
    vault: str
    daily_report_dir: str


@dataclass
class ClaudeConfig:
    config_dir: str


@dataclass
class AppConfig:
    obsidian: ObsidianConfig
    claude: ClaudeConfig


def load_config(path: Path) -> AppConfig:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    return AppConfig(
        obsidian=ObsidianConfig(**payload["obsidian"]),
        claude=ClaudeConfig(**payload["claude"]),
    )
