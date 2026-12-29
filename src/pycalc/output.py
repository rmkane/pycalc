"""Number formatting and safe writing to standard output or files."""

import errno
import stat
import sys
from collections.abc import Iterable
from contextlib import ExitStack
from pathlib import Path
from tempfile import NamedTemporaryFile

from .operators import Number


def format_number(value: Number) -> str:
    """Return the text of a number, or raise ValueError if it has too many digits."""
    try:
        return str(value)
    except ValueError as error:
        # Python caps the number of digits when converting integers to text.
        raise ValueError("integer result is too long to display") from error


def write_lines(lines: Iterable[str], destination: Path | None) -> None:
    """Write each line to standard output, or replace a file once all succeed.

    Lines are consumed lazily, so standard output shows each one immediately. If
    producing a line fails, an existing destination file keeps its contents.
    """
    if destination is None:
        for result in lines:
            try:
                print(result, flush=True)
            except OSError as error:
                # Windows can report a closed stdout pipe as EINVAL instead of EPIPE.
                if sys.platform == "win32" and error.errno == errno.EINVAL:
                    raise BrokenPipeError from error
                raise
        return

    try:
        mode = destination.lstat().st_mode
    except FileNotFoundError:
        mode = None
    if mode is not None and not stat.S_ISREG(mode):
        raise OSError(f"expected a regular file: {destination}")

    # Use a sibling so the final rename stays on one filesystem.
    with ExitStack() as cleanup:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=destination.parent,
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            cleanup.callback(temporary.unlink, missing_ok=True)
            for result in lines:
                stream.write(result + "\n")
        if mode is not None:
            temporary.chmod(mode & 0o777)
        temporary.replace(destination)
