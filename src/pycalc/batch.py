import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

from .calculator import calculate
from .exit_codes import ExitCode
from .limits import MAX_SOURCE_CHARS
from .operators import Number
from .output import write_lines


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
    value = (
        {"real": result.real, "imag": result.imag}
        if isinstance(result, complex)
        else result
    )
    return json.dumps({"line": line, "result": value}, allow_nan=False)


def run_lines(stream: TextIO, output: Path | None, *, jsonl: bool) -> ExitCode:
    status = ExitCode.SUCCESS

    def records() -> Iterator[str]:
        nonlocal status
        for index, source in enumerate(_sources(stream), start=1):
            if len(source) <= MAX_SOURCE_CHARS and not source.strip():
                continue
            try:
                value = calculate(source)
                yield _record(index, value) if jsonl else str(value)
            except (ValueError, ArithmeticError, RecursionError) as error:
                status = ExitCode.ERROR
                print(f"Error on input line {index}: {error}", file=sys.stderr)
                if jsonl:
                    yield json.dumps({"line": index, "error": str(error)})

        if status == ExitCode.ERROR and not jsonl and output is not None:
            raise _IncompleteBatch

    try:
        write_lines(records(), output)
    except _IncompleteBatch:
        return ExitCode.ERROR
    return status
