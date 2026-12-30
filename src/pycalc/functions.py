"""Built-in constants and functions."""

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final

from .operators import Number


@dataclass(frozen=True, slots=True)
class Function:
    """A named operation and the exact number of arguments it takes."""

    compute: Callable[..., Number]
    arity: int = 1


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

FUNCTIONS: Final[Mapping[str, Function]] = MappingProxyType(
    {
        # Rounding and comparison
        "abs": Function(abs),
        "floor": Function(math.floor),
        "ceil": Function(math.ceil),
        "min": Function(min, arity=2),
        "max": Function(max, arity=2),
        # Roots and distance
        "sqrt": Function(math.sqrt),
        "cbrt": Function(math.cbrt),
        "hypot": Function(math.hypot, arity=2),
        # Exponentials and logarithms
        "exp": Function(math.exp),
        "log": Function(math.log),
        "log10": Function(math.log10),
        # Trigonometry
        "sin": Function(math.sin),
        "cos": Function(math.cos),
        "tan": Function(math.tan),
        "asin": Function(math.asin),
        "acos": Function(math.acos),
        "atan": Function(math.atan),
        "atan2": Function(math.atan2, arity=2),
        # Angle conversion
        "degrees": Function(math.degrees),
        "radians": Function(math.radians),
    }
)

PREVIOUS_RESULT: Final = "ans"
BUILTIN_NAMES: Final = frozenset(
    {*CONSTANTS, *CONSTANT_ALIASES, *FUNCTIONS, PREVIOUS_RESULT}
)
