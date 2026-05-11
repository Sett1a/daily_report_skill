import argparse
from datetime import date
from pathlib import Path

from daily_report.config import load_config
from daily_report.runner import run_generate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daily-report")
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--today", action="store_true")
    generate.add_argument("--date")
    generate.add_argument("--config", default="config.json")
    return parser


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "generate" and not args.today and not args.date:
        parser.error("one of --today or --date is required")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "generate":
        target_date = date.today().isoformat() if args.today else args.date
        config = load_config(Path(args.config))
        result = run_generate(config, target_date)
        print(result.report_path)
    return 0
