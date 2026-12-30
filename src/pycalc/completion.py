"""Tab completion for terminal sessions."""

from collections.abc import Callable, Generator, Iterable
from contextlib import contextmanager

from .terminal import load_readline

type Candidates = Callable[[str], Iterable[str]]


def find_matches(text: str, names: Iterable[str]) -> list[str]:
    """Return the names that start with text, in alphabetical order."""
    return sorted(name for name in names if name.startswith(text))


@contextmanager
def tab_completion(candidates: Candidates) -> Generator[None]:
    """Complete names with Tab when the session has line editing.

    ``candidates`` receives the input before the current word and returns the names
    allowed there.
    """
    readline = load_readline()
    if readline is None:
        yield
        return

    def complete(text: str, state: int) -> str | None:
        # Readline asks for one match at a time until it receives None.
        before = readline.get_line_buffer()[: readline.get_begidx()]
        matches = find_matches(text, candidates(before))
        return matches[state] if state < len(matches) else None

    # macOS and some Python builds use libedit, which has its own binding syntax.
    libedit = "libedit" in (readline.__doc__ or "")
    readline.parse_and_bind("bind ^I rl_complete" if libedit else "tab: complete")
    previous = readline.get_completer()
    readline.set_completer(complete)
    try:
        yield
    finally:
        readline.set_completer(previous)
