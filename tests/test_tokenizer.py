import pytest

from pycalc import ExpressionError, calculate
from pycalc.tokenizer import tokenize


def test_tokenize() -> None:
    assert tokenize(" .5e-2 ** 3 ") == (".5e-2", "**", "3")


def test_longest_operator_and_unknown_token() -> None:
    assert tokenize("1**2*3@") == ("1", "**", "2", "*", "3", "@")


def test_floor_division_is_one_token() -> None:
    assert tokenize("[9//2] % 3") == ("[", "9", "//", "2", "]", "%", "3")
    assert tokenize("/ /") == ("/", "/")


@pytest.mark.parametrize("source", ["\u0663 + 1", "1\u0663", "1.\u0663"])
def test_non_ascii_digits_are_rejected(source: str) -> None:
    with pytest.raises(ExpressionError):
        calculate(source)
