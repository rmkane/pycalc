"""Splitting of source text into tokens."""

import re
from typing import Final

from .limits import MAX_SOURCE_CHARS
from .operators import BINARY_OPERATORS

type Tokens = tuple[str, ...]

NUMBER_PATTERN: Final = r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
NAME_PATTERN: Final = r"[A-Za-z_][A-Za-z_0-9]*"
# Match longer operators first, then preserve unknown characters for the parser.
_OPERATOR_PATTERN: Final = "|".join(
    re.escape(op) for op in sorted(BINARY_OPERATORS, key=len, reverse=True)
)
TOKEN_PATTERN: Final = re.compile(
    rf"{NUMBER_PATTERN}|{NAME_PATTERN}|{_OPERATOR_PATTERN}|\S"
)


def tokenize(source: str) -> Tokens:
    """Split source into numbers, names, operators, and other single characters.

    Unknown characters are kept for the parser to reject. Raises ValueError if the
    source is too long.
    """
    if len(source) > MAX_SOURCE_CHARS:
        raise ValueError(f"expression exceeds {MAX_SOURCE_CHARS} characters")
    return tuple(TOKEN_PATTERN.findall(source))


def token_offset(source: str, index: int) -> int:
    """Resolve offsets only on failure, keeping the normal token stream compact."""
    for position, match in enumerate(TOKEN_PATTERN.finditer(source)):
        if position == index:
            return match.start()
    return len(source.rstrip())
