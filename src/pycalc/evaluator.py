import cmath
from typing import assert_never

from .ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode
from .functions import CONSTANTS, FUNCTIONS
from .limits import MAX_INTEGER_BITS
from .operators import BINARY_OPERATORS, UNARY_OPERATORS, Number


def evaluate(node: Node) -> Number:
    match node:
        case LiteralNode(value):
            result = value
        case NameNode(name):
            result = CONSTANTS[name]
        case CallNode(name, argument):
            arg = evaluate(argument)
            if isinstance(arg, complex):
                raise ValueError(f"{name} requires a real argument")
            try:
                result = FUNCTIONS[name](arg)
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from error
        case UnaryNode(op, operand):
            return UNARY_OPERATORS[op](evaluate(operand))
        case BinaryNode(op, left, right):
            result = BINARY_OPERATORS[op](evaluate(left), evaluate(right))
        case _:
            assert_never(node)
    if isinstance(result, int):
        if result.bit_length() > MAX_INTEGER_BITS:
            raise OverflowError(f"integer exceeds {MAX_INTEGER_BITS} bits")
    elif not cmath.isfinite(result):
        raise OverflowError("non-finite numeric value")
    return result
