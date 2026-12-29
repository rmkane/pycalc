import argparse
import sys
from collections.abc import Sequence

from . import calculate
from .repl import run_repl


def run_expression(source: str) -> int:
    try:
        print(calculate(source))
    except (ValueError, ArithmeticError, RecursionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pycalc",
        description="Evaluate an expression or start an interactive calculator.",
        epilog='Example: pycalc "2 * (3 + 4)"',
    )
    parser.add_argument(
        "-i", "--interactive", action="store_true", help="force interactive mode"
    )
    parser.add_argument(
        "expression", nargs="*", help="omit to start a session or read piped input"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = list(sys.argv[1:] if argv is None else argv)
    # Keep expressions like "-2^2" from being parsed as options.
    if (
        args
        and args[0].startswith("-")
        and args[0] not in ("-h", "--help", "-i", "--interactive", "--")
    ):
        args.insert(0, "--")
    options = parser.parse_args(args)
    if options.expression:
        if options.interactive:
            parser.error("--interactive cannot be combined with an expression")
        return run_expression(" ".join(options.expression))
    if options.interactive or sys.stdin.isatty():
        return run_repl(run_expression)
    return run_expression(sys.stdin.read())
