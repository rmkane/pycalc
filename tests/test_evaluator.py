from typing import cast

import pytest

from pycalc.ast import BinaryNode, LiteralNode, Node, UnaryNode
from pycalc.evaluator import evaluate


def test_signed_exponent() -> None:
    assert (
        evaluate(BinaryNode("**", LiteralNode(2), UnaryNode("-", LiteralNode(3))))
        == 0.125
    )


def test_zero_division() -> None:
    with pytest.raises(ZeroDivisionError):
        evaluate(BinaryNode("/", LiteralNode(1), LiteralNode(0)))


def test_unknown_node_fails_instead_of_returning_none() -> None:
    # Simulate an unsupported node supplied by an untyped caller.
    with pytest.raises(AssertionError):
        evaluate(cast(Node, object()))
