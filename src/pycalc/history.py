"""Input history for terminal sessions."""

import os
from collections.abc import Generator
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import Final

from .terminal import load_readline

HISTORY_LIMIT: Final = 500


@contextmanager
def session_history() -> Generator[None]:
    """Persist terminal history when readline and a writable path are available."""
    readline = load_readline()
    if readline is None:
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
