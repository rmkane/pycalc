"""Calculation of a syntax tree's value."""

import math
from collections.abc import Sequence
from typing import assert_never

from .ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode
from .functions import CONSTANTS, FUNCTIONS, PREVIOUS_RESULT
from .limits import MAX_INTEGER_BITS
from .operators import BINARY_OPERATORS, UNARY_OPERATORS, Number


def evaluate(node: Node, *, ans: Number | None = None) -> Number:
    """Calculate the value of a syntax tree.

    ``ans`` is the previous result, or None when there is none. Raises ValueError
    for values outside a function's domain and ArithmeticError for division by
    zero or results beyond the numeric limits.
    """
    # Operator chains build left-deep trees. Walk that side without recursion
    # so a long sum is not mistaken for deep nesting.
    pending: list[BinaryNode] = []
    while isinstance(node, BinaryNode):
        pending.append(node)
        node = node.left
    result = _evaluate_operand(node, ans)
    while pending:
        parent = pending.pop()
        right = evaluate(parent.right, ans=ans)
        result = _check_result(BINARY_OPERATORS[parent.op](result, right))
    return result


def _evaluate_operand(
    node: LiteralNode | NameNode | CallNode | UnaryNode, ans: Number | None
) -> Number:
    match node:
        case LiteralNode(value):
            return _check_result(value)
        case NameNode(name) if name == PREVIOUS_RESULT:
            if ans is None:
                raise ValueError("ans requires a previous result in this session")
            return _check_result(ans)
        case NameNode(name):
            return CONSTANTS[name]
        case CallNode(name, arguments):
            values = [evaluate(argument, ans=ans) for argument in arguments]
            return _check_result(_call(name, values))
        case UnaryNode(op, operand):
            return UNARY_OPERATORS[op](evaluate(operand, ans=ans))
        case _:
            assert_never(node)


def _call(name: str, arguments: Sequence[Number]) -> Number:
    try:
        return FUNCTIONS[name].compute(*arguments)
    except ValueError as error:
        raise ValueError(f"{name}: {error}") from error
    except OverflowError as error:
        raise OverflowError(f"{name}: value is too large for a float") from error


def _check_result(result: Number) -> Number:
    if isinstance(result, int):
        if result.bit_length() > MAX_INTEGER_BITS:
            raise OverflowError(f"integer exceeds {MAX_INTEGER_BITS} bits")
    elif not math.isfinite(result):
        raise OverflowError("non-finite numeric value")
    return result
