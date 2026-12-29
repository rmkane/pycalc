import argparse
import os
import re
import sys
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Final

from . import ExpressionError, calculate, parse_source
from .exit_codes import ExitCode
from .formatters import FORMATTERS, format_ast
from .functions import CONSTANTS, FUNCTIONS
from .limits import MAX_SOURCE_CHARS
from .output import write_output
from .repl import run_repl
from .version import PROGRAM_NAME, VERSION_LABEL

_NAMES: Final = "|".join((*CONSTANTS, *FUNCTIONS))
_SIGNED_OPERAND: Final = re.compile(rf"^-+(?:[\d.(\[{{+\s]|(?:{_NAMES})\b)")


def run_expression(
    source: str, *, ast_format: str | None = None, output: Path | None = None
) -> ExitCode:
    try:
        result = (
            format_ast(parse_source(source), ast_format)
            if ast_format
            else str(calculate(source))
        )
        write_output(result, output)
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
        return ExitCode.SUCCESS
    return ExitCode.ERROR


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME,
        allow_abbrev=False,
        description="Evaluate an expression or start an interactive calculator.",
        epilog='Example: pycalc "2 * (3 + 4)"',
    )
    parser.add_argument("-V", "--version", action="version", version=VERSION_LABEL)
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        type=Path,
        help="write output to FILE (default: stdout, '-' for stdout)",
    )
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
        "expression", nargs="*", help="expression to evaluate or '-' to read stdin"
    )
    return parser


def normalize_args(args: Sequence[str]) -> list[str]:
    # Whitespace is ignored by the tokenizer and protects signed operands
    # from argparse option handling, including in split expressions.
    return [
        " " + arg
        if (arg.startswith(" ") or _SIGNED_OPERAND.match(arg))
        and not (i and args[i - 1] in ("-o", "--output"))
        else arg
        for i, arg in enumerate(args)
    ]


def _dispatch(argv: Sequence[str] | None) -> ExitCode:
    parser = build_parser()
    args = sys.argv[1:] if argv is None else argv
    options = parser.parse_args(normalize_args(args))
    if options.format and not options.ast:
        parser.error("--format requires --ast")
    ast_format = (options.format or "tree") if options.ast else None
    output = None if options.output == Path("-") else options.output
    run = partial(run_expression, ast_format=ast_format, output=output)
    if options.interactive:
        if options.expression:
            parser.error("--interactive cannot be combined with an expression")
        if output is not None:
            parser.error("--interactive cannot write to an output file")
        return run_repl(run)
    if options.expression and options.expression != ["-"]:
        # Undo normalization after argparse has removed flags and the -- marker.
        return run(" ".join(arg.removeprefix(" ") for arg in options.expression))
    source = ""
    if options.expression or not sys.stdin.isatty():
        source = sys.stdin.read(MAX_SOURCE_CHARS + 1)
    if not source.strip():
        parser.error(
            "provide an expression like '3*2', pipe one in, or use -i for the REPL"
        )
    return run(source)


def main(argv: Sequence[str] | None = None) -> ExitCode:
    try:
        return _dispatch(argv)
    except KeyboardInterrupt:
        return ExitCode.INTERRUPTED
    except BrokenPipeError:
        # Prevent a second flush to the closed pipe during interpreter shutdown.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
        return ExitCode.ERROR
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return ExitCode.ERROR
