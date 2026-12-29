import operator
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final, Literal

type Number = int | float | complex
type UnaryOp = Literal["+", "-"]
type BinaryOp = Literal["+", "-", "*", "/", "^", "**"]

ADDITIVE_OPS: Final[tuple[BinaryOp, ...]] = ("+", "-")
MULTIPLICATIVE_OPS: Final[tuple[BinaryOp, ...]] = ("*", "/")
POWER_OPS: Final[tuple[BinaryOp, ...]] = ("^", "**")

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
            "^": operator.pow,
            "**": operator.pow,
        }
    )
)
