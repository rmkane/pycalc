from pycalc.ast import BinaryNode, LiteralNode, UnaryNode
from pycalc.parser import parse
from pycalc.tokenizer import tokenize


def test_multiplication_precedence() -> None:
    assert parse(tokenize("2 + 3 * 4")) == BinaryNode(
        "+", LiteralNode(2), BinaryNode("*", LiteralNode(3), LiteralNode(4))
    )


def test_power_binds_before_sign() -> None:
    assert parse(tokenize("-2^3")) == UnaryNode(
        "-", BinaryNode("^", LiteralNode(2), LiteralNode(3))
    )
