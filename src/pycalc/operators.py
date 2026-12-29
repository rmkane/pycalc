import operator
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final, Literal

from .limits import MAX_INTEGER_BITS

type Number = int | float | complex
type UnaryOp = Literal["+", "-"]
type BinaryOp = Literal["+", "-", "*", "/", "//", "%", "^", "**"]

ADDITIVE_OPS: Final[tuple[BinaryOp, ...]] = ("+", "-")
MULTIPLICATIVE_OPS: Final[tuple[BinaryOp, ...]] = ("*", "/", "//", "%")
POWER_OPS: Final[tuple[BinaryOp, ...]] = ("^", "**")


def _power(base: Number, exponent: Number) -> Number:
    # Reject powers whose minimum size already exceeds the budget.
    if (
        isinstance(base, int)
        and isinstance(exponent, int)
        and abs(base) > 1
        and (base.bit_length() - 1) * exponent >= MAX_INTEGER_BITS
    ):
        raise OverflowError(f"integer exceeds {MAX_INTEGER_BITS} bits")
    try:
        return base**exponent
    except OverflowError as error:
        raise OverflowError("result is too large for a float") from error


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
            "^": _power,
            "**": _power,
        }
    )
)
