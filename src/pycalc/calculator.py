"""The steps that turn source text into an answer or a syntax tree."""

from .ast import Node
from .errors import ExpressionError, ParseError
from .evaluator import evaluate
from .operators import Number
from .parser import Names, parse
from .tokenizer import token_offset, tokenize


def calculate(source: str) -> Number:
    """Evaluate an arithmetic expression.

    The result is an int or a float. The ``/`` operator always gives a float.

    >>> calculate("2 + 3 * 4")
    14
    >>> calculate("sqrt(9)")
    3.0

    Raises:

    - `pycalc.errors.ExpressionError` for invalid syntax or unknown names.
    - ValueError for source that is too long, values outside a function's domain,
      or fractional powers of negative numbers.
    - ZeroDivisionError for division by zero.
    - OverflowError for results beyond the numeric limits.
    - RecursionError for expressions that are nested too deeply.
    """
    return evaluate(parse_source(source))


def parse_source(source: str) -> Node:
    """Build a syntax tree without evaluating the expression.

    Problems that depend on values, such as division by zero, are not reported.

    >>> parse_source("1 / 0")
    BinaryNode(op='/', left=LiteralNode(value=1), right=LiteralNode(value=0))

    Raises:

    - `pycalc.errors.ExpressionError` for invalid syntax or unknown names.
    - ValueError for source that is too long.
    - RecursionError for expressions that are nested too deeply.
    """
    return parse_with_names(source, None)


def parse_with_names(source: str, names: Names | None) -> Node:
    """Build a syntax tree that may use names from an interactive session."""
    try:
        return parse(tokenize(source), names)
    except ParseError as error:
        offset = token_offset(source, error.index)
        raise ExpressionError(str(error), source, offset) from error
