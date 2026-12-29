import argparse
import re
import sys
from collections.abc import Sequence
from functools import partial
from typing import Final

from . import ExpressionError, calculate, parse_source
from .formatters import FORMATTERS, format_ast
from .repl import run_repl
from .version import PROGRAM_NAME, VERSION_LABEL

EXIT_SUCCESS: Final = 0
EXIT_ERROR: Final = 1
_SIGNED_OPERAND: Final = re.compile(r"^-+[\d.(\[{+\s]")


def run_expression(source: str, *, ast_format: str | None = None) -> int:
    try:
        result = (
            format_ast(parse_source(source), ast_format)
            if ast_format
            else str(calculate(source))
        )
        print(result)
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
        "-f",
        "--format",
        choices=tuple(FORMATTERS),
        help="AST output format (default: tree)",
    )
    parser.add_argument(
        "--ast", action="store_true", help="print the syntax tree without evaluating"
    )
    parser.add_argument(
        "-i", "--interactive", action="store_true", help="start an interactive session"
    )
    parser.add_argument(
        "expression", nargs="*", help="expression to evaluate or pipe to stdin"
    )
    return parser


def normalize_args(args: Sequence[str]) -> list[str]:
    # Whitespace is ignored by the tokenizer and protects signed operands
    # from argparse option handling, including in split expressions.
    return [
        " " + arg if (arg.startswith(" ") or _SIGNED_OPERAND.match(arg)) else arg
        for arg in args
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = sys.argv[1:] if argv is None else argv
    options = parser.parse_args(normalize_args(args))
    if options.format and not options.ast:
        parser.error("--format requires --ast")
    ast_format = (options.format or "tree") if options.ast else None
    run = partial(run_expression, ast_format=ast_format)
    if options.interactive:
        if options.expression:
            parser.error("--interactive cannot be combined with an expression")
        return run_repl(run)
    if options.expression:
        # Undo normalization after argparse has removed flags and the -- marker.
        return run(" ".join(arg.removeprefix(" ") for arg in options.expression))
    source = sys.stdin.read() if not sys.stdin.isatty() else ""
    if not source.strip():
        parser.error(
            "provide an expression like '3*2', pipe one in, or use -i for the REPL"
        )
    return run(source)
