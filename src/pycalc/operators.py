import operator
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final, Literal

type Number = int | float | complex
type UnaryOp = Literal["+", "-"]
type BinaryOp = Literal["+", "-", "*", "/", "//", "%", "^", "**"]

ADDITIVE_OPS: Final[tuple[BinaryOp, ...]] = ("+", "-")
MULTIPLICATIVE_OPS: Final[tuple[BinaryOp, ...]] = ("*", "/", "//", "%")
POWER_OPS: Final[tuple[BinaryOp, ...]] = ("^", "**")


def _real(value: Number) -> int | float:
    if isinstance(value, complex):
        raise ValueError("floor division and modulo require real operands")
    return value


UNARY_OPERATORS: Final[Mapping[UnaryOp, Callable[[Number], Number]]] = MappingProxyType(
    {"+": operator.pos, "-": operator.neg}
)
BINARY_OPERATORS: Final[Mapping[BinaryOp, Callable[[Number, Number], Number]]] = (
    MappingProxyType(
        {
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "/": operator.truediv,
            "//": lambda a, b: _real(a) // _real(b),
            "%": lambda a, b: _real(a) % _real(b),
            "^": operator.pow,
            "**": operator.pow,
        }
    )
)
