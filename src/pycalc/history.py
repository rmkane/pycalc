"""Input history for terminal sessions."""

import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import Final

HISTORY_LIMIT: Final = 500


@contextmanager
def session_history() -> Iterator[None]:
    """Persist terminal history when readline and a writable path are available."""
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        yield
        return
    try:
        # Importing readline enables line editing even without a history file.
        import readline
    except ImportError:
        yield
        return
    location = os.environ.get("PYCALC_HISTORY", "~/.pycalc_history")
    if not location:
        yield
        return
    try:
        path = Path(location).expanduser()
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise OSError("expected a regular history file")
        path.touch(mode=0o600, exist_ok=True)
        if path.stat().st_size:
            readline.read_history_file(str(path))
    except (OSError, RuntimeError):
        yield
        return
    try:
        yield
    finally:
        with suppress(OSError):
            readline.set_history_length(HISTORY_LIMIT)
            readline.write_history_file(str(path))
