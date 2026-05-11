import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daily-report")
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--today", action="store_true")
    generate.add_argument("--date")
    return parser


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "generate" and not args.today and not args.date:
        parser.error("one of --today or --date is required")
    return args


def main(argv: list[str] | None = None) -> int:
    parse_args(argv)
    return 0
