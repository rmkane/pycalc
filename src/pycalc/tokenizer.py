import re
from typing import Final

from .operators import BINARY_OPERATORS

type Tokens = tuple[str, ...]

NUMBER_PATTERN: Final = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
# Match longer operators first, then preserve unknown characters for the parser.
_OPERATOR_PATTERN: Final = "|".join(
    re.escape(op) for op in sorted(BINARY_OPERATORS, key=len, reverse=True)
)
TOKEN_PATTERN: Final = re.compile(rf"{NUMBER_PATTERN}|{_OPERATOR_PATTERN}|\S")


def tokenize(source: str) -> Tokens:
    return tuple(TOKEN_PATTERN.findall(source))
