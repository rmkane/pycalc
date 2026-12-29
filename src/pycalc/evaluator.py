from typing import assert_never

from .ast import BinaryNode, LiteralNode, Node, UnaryNode
from .operators import BINARY_OPERATORS, UNARY_OPERATORS, Number


def evaluate(node: Node) -> Number:
    match node:
        case LiteralNode(value):
            return value
        case UnaryNode(op, operand):
            return UNARY_OPERATORS[op](evaluate(operand))
        case BinaryNode(op, left, right):
            return BINARY_OPERATORS[op](evaluate(left), evaluate(right))
        case _:
            assert_never(node)
