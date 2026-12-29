from .evaluator import evaluate
from .operators import Number
from .parser import parse
from .tokenizer import tokenize

__all__ = ["Number", "calculate"]


def calculate(source: str) -> Number:
    """Evaluate an arithmetic expression."""
    return evaluate(parse(tokenize(source)))
