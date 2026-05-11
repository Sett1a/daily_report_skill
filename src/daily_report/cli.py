import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daily-report")
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate")
    generate.add_argument("--today", action="store_true")
    generate.add_argument("--date")
    return parser


def main() -> int:
    build_parser().parse_args()
    return 0
