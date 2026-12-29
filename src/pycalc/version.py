"""Program name and installed version."""

from importlib.metadata import version
from typing import Final

PROGRAM_NAME: Final = "pycalc"
VERSION_LABEL: Final = f"{PROGRAM_NAME} {version(PROGRAM_NAME)}"
