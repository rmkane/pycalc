from collections.abc import Callable
from contextlib import suppress
from importlib.metadata import version
from typing import Final

PROMPT: Final = "pycalc> "
EXIT_COMMANDS: Final = frozenset({"exit", "quit"})
HELP_COMMAND: Final = "help"
WELCOME_MESSAGE: Final = "Type 'help' for help or 'exit' to quit."
HELP_TEXT: Final = (
    "Use +, -, *, /, ^ or ** and parentheses.\n"
    "Example: (2 + 3) ** 2\n"
    "Type exit or quit, or press Ctrl+D to leave."
)


def run_repl(run_expression: Callable[[str], int]) -> int:
    with suppress(ImportError):
        import readline  # noqa: F401 - enable input editing and session history

    print(f"pycalc {version('pycalc')}")
    print(WELCOME_MESSAGE)
    while True:
        try:
            line = input(PROMPT).strip()
            if line in EXIT_COMMANDS:
                return 0
            if line == HELP_COMMAND:
                print(HELP_TEXT)
            elif line:
                run_expression(line)
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
