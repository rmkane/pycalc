"""Access to line editing for terminal sessions."""

import sys
from types import ModuleType


def load_readline() -> ModuleType | None:
    """Return readline, or None without a terminal or on platforms that lack it.

    Loading the module turns on line editing for ``input``.
    """
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return None
    try:
        import readline
    except ImportError:
        return None
    return readline
