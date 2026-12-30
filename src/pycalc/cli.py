"""Command-line options, one-shot calculations, and error reporting."""

import argparse
import json
import os
import re
import sys
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Final

from . import ExpressionError, Number
from .batch import run_lines
from .calculator import parse_with_names
from .errors import describe_error
from .evaluator import evaluate
from .exit_codes import ExitCode
from .formatters import FORMATTERS, format_ast
from .functions import BUILTIN_NAMES
from .limits import MAX_SOURCE_CHARS
from .output import format_number, write_lines
from .parser import Names
from .repl import run_repl
from .tokenizer import tokenize
from .version import PROGRAM_NAME, VERSION_LABEL

_NAMES: Final = "|".join(BUILTIN_NAMES)
_SIGNED_OPERAND: Final = re.compile(rf"^-+(?:[\d.(\[{{+\s]|(?:{_NAMES})\b)")


def _render(
    source: str, ans: Number | None, variables: Names | None, mode: str | None
) -> Number | str:
    """Return the answer, or the text of the tokens or syntax tree for a mode."""
    if mode == "tokens":
        return json.dumps(tokenize(source))
    node = parse_with_names(source, variables)
    if mode:
        return format_ast(node, mode)
    return evaluate(node, ans=ans)


def run_expression(
    source: str,
    ans: Number | None = None,
    variables: Names | None = None,
    *,
    mode: str | None = None,
    output: Path | None = None,
) -> Number | str | None:
    """Evaluate or inspect an expression, then write the result.

    ``mode`` is None to evaluate, "tokens" to list tokens, or an AST format name.
    ``variables`` is None where names cannot be assigned. The result goes to
    ``output``, or to standard output if it is None.

    Returns None after reporting an expression or calculation error on standard
    error. Failures to write the result raise OSError.
    """
    try:
        result = _render(source, ans, variables, mode)
        text = result if isinstance(result, str) else format_number(result)
        write_lines((text,), output)
    except ExpressionError as error:
        print(f"Error: {error}", file=sys.stderr)
        if error.text:
            print(error.text.expandtabs(), file=sys.stderr)
            width = len(error.text[: error.column - 1].expandtabs())
            print(" " * width + "^", file=sys.stderr)
    except (ValueError, ArithmeticError, RecursionError) as error:
        print(f"Error: {describe_error(error)}", file=sys.stderr)
    else:
        return result
    return None


def build_parser() -> argparse.ArgumentParser:
    """Define the command-line options and their help text."""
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
        choices=(*FORMATTERS, "jsonl"),
        help="AST format (default: tree), or jsonl with --lines",
    )
    inspection = parser.add_mutually_exclusive_group()
    inspection.add_argument(
        "--ast", action="store_true", help="print the syntax tree without evaluating"
    )
    inspection.add_argument(
        "--tokens", action="store_true", help="print tokens as a JSON array"
    )
    sessions = parser.add_mutually_exclusive_group()
    sessions.add_argument(
        "--lines",
        action="store_true",
        help="evaluate each nonblank stdin line independently",
    )
    sessions.add_argument(
        "-i", "--interactive", action="store_true", help="start an interactive session"
    )
    parser.add_argument(
        "expression", nargs="*", help="expression to evaluate or '-' to read stdin"
    )
    return parser


def normalize_args(args: Sequence[str]) -> list[str]:
    """Mark arguments such as ``-2^2`` so argparse does not read them as options.

    Each marked argument gains a leading space. The value after ``-o`` or
    ``--output`` is left alone because it is a file name.
    """
    # Whitespace is ignored by the tokenizer and protects signed operands
    # from argparse option handling, including in split expressions.
    return [
        " " + arg
        if (arg.startswith(" ") or _SIGNED_OPERAND.match(arg))
        and not (i and args[i - 1] in ("-o", "--output"))
        else arg
        for i, arg in enumerate(args)
    ]


def _validate_options(
    parser: argparse.ArgumentParser, options: argparse.Namespace
) -> None:
    """Exit with a usage error if --lines, --format, or --ast conflict."""
    if options.lines:
        if options.ast or options.tokens or options.expression not in ([], ["-"]):
            parser.error("--lines expects stdin and cannot inspect expressions")
        if options.format not in (None, "jsonl"):
            parser.error("--lines supports only --format jsonl")
    elif options.format == "jsonl":
        parser.error("--format jsonl requires --lines")
    elif options.format and not options.ast:
        parser.error("--format requires --ast")


def _dispatch(argv: Sequence[str] | None) -> ExitCode:
    """Parse the arguments and run batch, interactive, or one-shot mode."""
    parser = build_parser()
    args = sys.argv[1:] if argv is None else argv
    options = parser.parse_args(normalize_args(args))
    _validate_options(parser, options)
    output = None if options.output == Path("-") else options.output
    if options.lines:
        return run_lines(sys.stdin, output, jsonl=options.format == "jsonl")
    mode = (options.format or "tree") if options.ast else None
    run = partial(
        run_expression, mode="tokens" if options.tokens else mode, output=output
    )
    if options.interactive:
        if options.expression:
            parser.error("--interactive cannot be combined with an expression")
        if output is not None:
            parser.error("--interactive cannot write to an output file")
        return run_repl(run, inspecting=options.ast or options.tokens)
    if options.expression and options.expression != ["-"]:
        # Undo normalization after argparse has removed flags and the -- marker.
        source = " ".join(arg.removeprefix(" ") for arg in options.expression)
    else:
        source = (
            sys.stdin.read(MAX_SOURCE_CHARS + 1)
            if options.expression or not sys.stdin.isatty()
            else ""
        )
        if not source.strip():
            parser.error(
                "provide an expression like '3*2', pipe one in, or use -i for the REPL"
            )
    return ExitCode.ERROR if run(source) is None else ExitCode.SUCCESS


def main(argv: Sequence[str] | None = None) -> ExitCode:
    """Run pycalc and return its exit status.

    ``argv`` defaults to the process arguments. Interrupts, closed pipes, and file
    errors become exit statuses. Invalid options raise SystemExit from argparse.
    """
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
