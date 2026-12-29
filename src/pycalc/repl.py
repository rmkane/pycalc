from collections.abc import Callable
from contextlib import suppress
from typing import Final

from .version import PROGRAM_NAME, VERSION_LABEL

PROMPT: Final = f"{PROGRAM_NAME}> "
EXIT_COMMANDS: Final = frozenset({"exit", "quit"})
HELP_COMMAND: Final = "help"
WELCOME_MESSAGE: Final = "Type 'help' for help or 'exit' to quit."
HELP_TEXT: Final = (
    "Use +, -, *, /, //, %, ^ or **. Group with (), [] or {}.\n"
    "Example: (2 + 3) ** 2\n"
    "Type exit or quit, or press Ctrl+D to leave."
)


def run_repl(run_expression: Callable[[str], int]) -> int:
    with suppress(ImportError):
        import readline  # noqa: F401 - enable input editing and session history

    print(VERSION_LABEL)
    print(WELCOME_MESSAGE)
    while True:
        try:
            source = input(PROMPT)
            line = source.strip()
            if line in EXIT_COMMANDS:
                return 0
            if line == HELP_COMMAND:
                print(HELP_TEXT)
            elif line:
                run_expression(source)
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
