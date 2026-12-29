import cmath
from typing import assert_never

from .ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode
from .functions import CONSTANTS, FUNCTIONS
from .limits import MAX_INTEGER_BITS
from .operators import BINARY_OPERATORS, UNARY_OPERATORS, Number


def evaluate(node: Node, *, ans: Number | None = None) -> Number:
    match node:
        case LiteralNode(value):
            result = value
        case NameNode("ans"):
            if ans is None:
                raise ValueError("ans requires a previous result in this session")
            result = ans
        case NameNode(name):
            result = CONSTANTS[name]
        case CallNode(name, argument):
            arg = evaluate(argument, ans=ans)
            if isinstance(arg, complex):
                raise ValueError(f"{name} requires a real argument")
            try:
                result = FUNCTIONS[name](arg)
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from error
        case UnaryNode(op, operand):
            return UNARY_OPERATORS[op](evaluate(operand, ans=ans))
        case BinaryNode(op, left, right):
            result = BINARY_OPERATORS[op](
                evaluate(left, ans=ans), evaluate(right, ans=ans)
            )
        case _:
            assert_never(node)
    if isinstance(result, int):
        if result.bit_length() > MAX_INTEGER_BITS:
            raise OverflowError(f"integer exceeds {MAX_INTEGER_BITS} bits")
    elif not cmath.isfinite(result):
        raise OverflowError("non-finite numeric value")
    return result
