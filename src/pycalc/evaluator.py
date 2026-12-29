import operator
from collections.abc import Callable

from .ast import BinaryNode, BinaryOp, LiteralNode, Node, Number, UnaryNode, UnaryOp

UNARY_OPERATORS: dict[UnaryOp, Callable[[Number], Number]] = {
    "+": operator.pos,
    "-": operator.neg,
}

BINARY_OPERATORS: dict[BinaryOp, Callable[[Number, Number], Number]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "^": operator.pow,
    "**": operator.pow,
}


def evaluate(node: Node) -> Number:
    match node:
        case LiteralNode(value):
            return value
        case UnaryNode(op, operand):
            return UNARY_OPERATORS[op](evaluate(operand))
        case BinaryNode(op, left, right):
            return BINARY_OPERATORS[op](evaluate(left), evaluate(right))
