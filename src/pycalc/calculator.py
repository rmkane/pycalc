"""The steps that turn source text into an answer or a syntax tree."""

from .ast import Node
from .errors import ExpressionError, ParseError
from .evaluator import evaluate
from .operators import Number
from .parser import Names, parse
from .tokenizer import token_offset, tokenize


def calculate(source: str) -> Number:
    """Evaluate an arithmetic expression."""
    return evaluate(parse_source(source))


def parse_source(source: str) -> Node:
    """Build a syntax tree without evaluating the expression."""
    return parse_with_names(source, None)


def parse_with_names(source: str, names: Names | None) -> Node:
    """Build a syntax tree that may use names from an interactive session."""
    try:
        return parse(tokenize(source), names)
    except ParseError as error:
        offset = token_offset(source, error.index)
        raise ExpressionError(str(error), source, offset) from error
