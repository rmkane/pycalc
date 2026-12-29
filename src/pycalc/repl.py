from collections.abc import Callable
from textwrap import fill
from typing import Final

from .exit_codes import ExitCode
from .functions import CONSTANTS, FUNCTIONS
from .history import session_history
from .operators import Number
from .version import PROGRAM_NAME, VERSION_LABEL

PROMPT: Final = f"{PROGRAM_NAME}> "
EXIT_COMMANDS: Final = frozenset({"exit", "quit"})
HELP_COMMAND: Final = "help"
WELCOME_MESSAGE: Final = "Type 'help' for help or 'exit' to quit."
_FUNCTION_HELP: Final = fill(
    f"Functions: {', '.join(FUNCTIONS)}.", width=79, subsequent_indent="  "
)
HELP_TEXT: Final = (
    "Use +, -, *, /, //, %, ^ or **. Group with (), [] or {}.\n"
    f"Constants: {', '.join(CONSTANTS)}. Previous result: ans.\n"
    f"{_FUNCTION_HELP}\n"
    "Examples: (2 + 3) ** 2, sqrt(9), hypot(3, 4)\n"
    "Type exit or quit, or press Ctrl+D to leave."
)


@session_history()
def run_repl(
    run_expression: Callable[[str, Number | None], Number | str | None],
) -> ExitCode:
    ans: Number | None = None

    print(VERSION_LABEL)
    print(WELCOME_MESSAGE)
    while True:
        try:
            source = input(PROMPT)
            line = source.strip()
            if line in EXIT_COMMANDS:
                return ExitCode.SUCCESS
            if line == HELP_COMMAND:
                print(HELP_TEXT)
            elif line:
                result = run_expression(source, ans)
                if isinstance(result, (int, float)):
                    ans = result
        except EOFError:
            print()
            return ExitCode.SUCCESS
        except KeyboardInterrupt:
            print()
