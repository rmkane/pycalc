"""Batch mode, which evaluates each input line independently."""

import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

from .calculator import calculate
from .errors import describe_error
from .exit_codes import ExitCode
from .limits import MAX_SOURCE_CHARS
from .operators import Number
from .output import format_number, write_lines


class _IncompleteBatch(Exception):
    """Prevent replacing a plain output file with a partial result set."""


def _sources(stream: TextIO) -> Iterator[str]:
    # Drain oversized lines in bounded chunks before continuing with the next.
    size = MAX_SOURCE_CHARS + 2
    while line := stream.readline(size):
        source = line.removesuffix("\n")
        while len(line) == size and not line.endswith("\n"):
            line = stream.readline(size)
        yield source


def _record(line: int, result: Number) -> str:
    return json.dumps({"line": line, "result": result}, allow_nan=False)


def run_lines(stream: TextIO, output: Path | None, *, jsonl: bool) -> ExitCode:
    """Evaluate each nonblank line and report failures without stopping.

    Returns an error status if any line failed. A plain batch with failures leaves
    an existing output file unchanged, while JSON Lines records every failure.
    """
    status = ExitCode.SUCCESS

    def records() -> Iterator[str]:
        nonlocal status
        for index, source in enumerate(_sources(stream), start=1):
            if len(source) <= MAX_SOURCE_CHARS and not source.strip():
                continue
            try:
                value = calculate(source)
                text = format_number(value)
                yield _record(index, value) if jsonl else text
            except (ValueError, ArithmeticError, RecursionError) as error:
                status = ExitCode.ERROR
                message = describe_error(error)
                print(f"Error on input line {index}: {message}", file=sys.stderr)
                if jsonl:
                    yield json.dumps({"line": index, "error": message})

        if status == ExitCode.ERROR and not jsonl and output is not None:
            raise _IncompleteBatch

    try:
        write_lines(records(), output)
    except _IncompleteBatch:
        return ExitCode.ERROR
    return status
