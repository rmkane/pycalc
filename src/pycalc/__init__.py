from .errors import ExpressionError, ParseError
from .evaluator import evaluate
from .operators import Number
from .parser import parse
from .tokenizer import token_offset, tokenize

__all__ = ["ExpressionError", "Number", "calculate"]


def calculate(source: str) -> Number:
    """Evaluate an arithmetic expression."""
    try:
        node = parse(tokenize(source))
    except ParseError as error:
        offset = token_offset(source, error.index)
        raise ExpressionError(str(error), source, offset) from error
    return evaluate(node)
