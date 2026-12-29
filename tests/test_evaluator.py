import pytest

from pycalc.ast import BinaryNode, LiteralNode, UnaryNode
from pycalc.evaluator import evaluate


def test_signed_exponent() -> None:
    assert (
        evaluate(BinaryNode("**", LiteralNode(2), UnaryNode("-", LiteralNode(3))))
        == 0.125
    )


def test_zero_division() -> None:
    with pytest.raises(ZeroDivisionError):
        evaluate(BinaryNode("/", LiteralNode(1), LiteralNode(0)))
