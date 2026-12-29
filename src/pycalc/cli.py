import argparse
import re
import sys
from collections.abc import Sequence
from typing import Final

from . import ExpressionError, calculate
from .repl import run_repl
from .version import PROGRAM_NAME, VERSION_LABEL

EXIT_SUCCESS: Final = 0
EXIT_ERROR: Final = 1
_SIGNED_OPERAND: Final = re.compile(r"^-+[\d.(\[{+\s]")


def run_expression(source: str) -> int:
    try:
        print(calculate(source))
    except ExpressionError as error:
        print(f"Error: {error}", file=sys.stderr)
        if error.text:
            print(error.text.expandtabs(), file=sys.stderr)
            width = len(error.text[: error.column - 1].expandtabs())
            print(" " * width + "^", file=sys.stderr)
    except RecursionError:
        print("Error: expression is too deeply nested", file=sys.stderr)
    except (ValueError, ArithmeticError) as error:
        print(f"Error: {error}", file=sys.stderr)
    else:
        return EXIT_SUCCESS
    return EXIT_ERROR


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME,
        allow_abbrev=False,
        description="Evaluate an expression or start an interactive calculator.",
        epilog='Example: pycalc "2 * (3 + 4)"',
    )
    parser.add_argument("-V", "--version", action="version", version=VERSION_LABEL)
    parser.add_argument(
        "-i", "--interactive", action="store_true", help="start an interactive session"
    )
    parser.add_argument(
        "expression", nargs="*", help="expression to evaluate (or pipe one to stdin)"
    )
    return parser


def normalize_args(args: Sequence[str]) -> list[str]:
    # Whitespace is ignored by the tokenizer and protects signed operands
    # from argparse option handling, including in split expressions.
    return [" " + arg if _SIGNED_OPERAND.match(arg) else arg for arg in args]


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = sys.argv[1:] if argv is None else argv
    options = parser.parse_args(normalize_args(args))
    if options.expression:
        if options.interactive:
            parser.error("--interactive cannot be combined with an expression")
        # Use the original operands so argparse padding cannot shift diagnostics.
        operands = list(args)
        if "--" in operands:
            operands.remove("--")
        return run_expression(" ".join(operands))
    if options.interactive:
        return run_repl(run_expression)
    source = "" if sys.stdin.isatty() else sys.stdin.read()
    if not source.strip():
        parser.error(
            "provide an expression like '3*2', pipe one in, or use -i for the REPL"
        )
    return run_expression(source)
