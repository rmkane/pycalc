import math
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final

from .operators import Number

CONSTANTS: Final = MappingProxyType(
    {
        "pi": math.pi,
        "tau": math.tau,
        "e": math.e,
    }
)
CONSTANT_ALIASES: Final = MappingProxyType(
    {
        "π": "pi",
        "τ": "tau",
    }
)

FUNCTIONS: Final[Mapping[str, Callable[[Number], Number]]] = MappingProxyType(
    {
        "abs": abs,
        "sqrt": math.sqrt,
        "cbrt": math.cbrt,
        "exp": math.exp,
        "log": math.log,
        "log10": math.log10,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
    }
)
