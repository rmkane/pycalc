import math
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final

CONSTANTS: Final = MappingProxyType({"pi": math.pi, "tau": math.tau, "e": math.e})
FUNCTIONS: Final[Mapping[str, Callable[[float], float]]] = MappingProxyType(
    {"sin": math.sin, "cos": math.cos, "sqrt": math.sqrt, "log": math.log}
)
