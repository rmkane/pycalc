"""Exceptions that locate syntax errors, and messages for users."""


def describe_error(error: Exception) -> str:
    """Return a user-facing message, replacing Python's recursion wording."""
    if isinstance(error, RecursionError):
        return "expression is too deeply nested"
    return str(error)


class ParseError(ValueError):
    """A syntax error at a zero-based token index, including end of input."""

    def __init__(self, message: str, index: int) -> None:
        super().__init__(message)
        self.index = index


class ExpressionError(ValueError):
    """A syntax error with its position in the source.

    ``line`` and ``column`` count from one. ``text`` is the affected source line
    without its line break. An error at the end of the input points just past the
    last token.
    """

    def __init__(self, message: str, source: str, offset: int) -> None:
        self.line = source.count("\n", 0, offset) + 1
        start = source.rfind("\n", 0, offset) + 1
        self.column = offset - start + 1
        self.text = source[start:].partition("\n")[0]
        super().__init__(f"{message} at line {self.line}, column {self.column}")
