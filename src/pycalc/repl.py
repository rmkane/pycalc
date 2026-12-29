import re
import sys
from collections.abc import Callable
from textwrap import fill
from typing import Final

from .exit_codes import ExitCode
from .functions import CONSTANT_ALIASES, CONSTANTS, FUNCTIONS
from .history import session_history
from .operators import Number
from .output import format_number
from .parser import Names
from .version import PROGRAM_NAME, VERSION_LABEL

type RunExpression = Callable[[str, Number | None, Names | None], Number | str | None]

PROMPT: Final = f"{PROGRAM_NAME}> "
EXIT_COMMANDS: Final = frozenset({"exit", "quit"})
HELP_COMMAND: Final = "help"
VARIABLES_COMMAND: Final = "vars"
RESET_COMMAND: Final = "reset"
VARIABLE_PATTERN: Final = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
RESERVED_NAMES: Final = frozenset(
    {
        *CONSTANTS,
        *CONSTANT_ALIASES,
        *FUNCTIONS,
        *EXIT_COMMANDS,
        HELP_COMMAND,
        VARIABLES_COMMAND,
        RESET_COMMAND,
        "ans",
    }
)
WELCOME_MESSAGE: Final = "Type 'help' for help or 'exit' to quit."
_FUNCTION_HELP: Final = fill(
    f"Functions: {', '.join(FUNCTIONS)}.", width=79, subsequent_indent="  "
)
HELP_TEXT: Final = (
    "Use +, -, *, /, //, %, ^ or **. Group with (), [] or {}.\n"
    f"Constants: {', '.join(CONSTANTS)}. Previous result: ans.\n"
    f"{_FUNCTION_HELP}\n"
    "Examples: (2 + 3) ** 2, sqrt(9), hypot(3, 4)\n"
    "Assign a variable with r = 5. List them with vars. Clear them with reset.\n"
    "Type exit or quit, or press Ctrl+D to leave."
)


def split_assignment(source: str) -> tuple[str, str]:
    """Return the variable name, if any, and the expression to evaluate.

    Spaces replace the name so that error columns still match the typed line.
    """
    target, separator, expression = source.partition("=")
    if not separator:
        return "", source
    name = target.strip()
    if name in RESERVED_NAMES:
        raise ValueError(f"{name!r} is a built-in name and cannot be assigned")
    if not VARIABLE_PATTERN.fullmatch(name):
        raise ValueError(f"cannot assign to {name!r}. Use a name, as in r = 5")
    return name, " " * (len(target) + 1) + expression


def format_variables(variables: Names) -> str:
    if not variables:
        return "No variables. Assign one with r = 5."
    return "\n".join(
        f"{name} = {format_number(value)}" for name, value in variables.items()
    )


@session_history()
def run_repl(run_expression: RunExpression, *, inspecting: bool = False) -> ExitCode:
    """Run a session. Only this loop holds the previous result and variables."""
    ans: Number | None = None
    variables: dict[str, Number] = {}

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
            elif line == VARIABLES_COMMAND:
                print(format_variables(variables))
            elif line == RESET_COMMAND:
                ans = None
                variables.clear()
                print("Cleared variables and ans.")
            elif line:
                if inspecting:
                    run_expression(source, ans, None)
                    continue
                name, expression = split_assignment(source)
                result = run_expression(expression, ans, variables)
                if isinstance(result, (int, float)):
                    ans = result
                    if name:
                        variables[name] = result
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
        except EOFError:
            print()
            return ExitCode.SUCCESS
        except KeyboardInterrupt:
            print()
