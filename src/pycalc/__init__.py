from .ast import Node
from .errors import ExpressionError, ParseError
from .evaluator import evaluate
from .operators import Number
from .parser import parse
from .tokenizer import token_offset, tokenize

__all__ = ["ExpressionError", "Number", "calculate", "parse_source"]


def calculate(source: str) -> Number:
    """Evaluate an arithmetic expression."""
    return evaluate(parse_source(source))


def parse_source(source: str) -> Node:
    """Build a syntax tree without evaluating the expression."""
    try:
        return parse(tokenize(source))
    except ParseError as error:
        offset = token_offset(source, error.index)
        raise ExpressionError(str(error), source, offset) from error
