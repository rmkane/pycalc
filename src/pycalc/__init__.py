from .ast import Number
from .evaluator import evaluate
from .parser import parse
from .tokenizer import tokenize


def calculate(source: str) -> Number:
    return evaluate(parse(tokenize(source)))
