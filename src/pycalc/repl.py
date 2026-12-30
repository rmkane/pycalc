"""The interactive prompt, its commands, and its variables."""

import re
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from textwrap import fill
from typing import Final

from .completion import tab_completion
from .exit_codes import ExitCode
from .functions import BUILTIN_NAMES, CONSTANTS, FUNCTIONS, PREVIOUS_RESULT
from .history import session_history
from .operators import Number
from .output import format_number
from .parser import Names
from .tokenizer import NAME_PATTERN
from .version import PROGRAM_NAME, VERSION_LABEL

type RunExpression = Callable[[str, Number | None, Names | None], Number | str | None]

PROMPT: Final = f"{PROGRAM_NAME}> "
EXIT_COMMANDS: Final = frozenset({"exit", "quit"})
HELP_COMMAND: Final = "help"
VARIABLES_COMMAND: Final = "vars"
RESET_COMMAND: Final = "reset"
COMMANDS: Final = frozenset(
    {*EXIT_COMMANDS, HELP_COMMAND, VARIABLES_COMMAND, RESET_COMMAND}
)
RESERVED_NAMES: Final = BUILTIN_NAMES | COMMANDS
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


@dataclass(frozen=True, slots=True)
class Session:
    """The values that one line of input passes on to the next."""

    ans: Number | None = None
    variables: Names = field(default_factory=dict)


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
    if not re.fullmatch(NAME_PATTERN, name):
        raise ValueError(f"cannot assign to {name!r}. Use a name, as in r = 5")
    return name, " " * (len(target) + 1) + expression


def format_variables(variables: Names) -> str:
    """List each variable with its value, or explain how to assign one."""
    if not variables:
        return "No variables. Assign one with r = 5."
    return "\n".join(
        f"{name} = {format_number(value)}" for name, value in variables.items()
    )


def completion_candidates(before: str, variables: Names) -> Iterable[str]:
    """Return the names that can follow the input typed so far.

    Commands are complete lines, so they are offered only for the first word.
    """
    if not before.strip():
        yield from COMMANDS
    yield from CONSTANTS
    yield PREVIOUS_RESULT
    yield from (f"{name}(" for name in FUNCTIONS)
    yield from variables


def calculate_line(
    source: str, session: Session, run_expression: RunExpression
) -> Session:
    """Evaluate an expression or assignment and return the updated session."""
    name, expression = split_assignment(source)
    result = run_expression(expression, session.ans, session.variables)
    if not isinstance(result, (int, float)):
        return session
    assigned = {name: result} if name else {}
    return Session(result, {**session.variables, **assigned})


def run_line(
    source: str, session: Session, run_expression: RunExpression, inspecting: bool
) -> Session:
    """Run a command or expression and return the session for the next line."""
    line = source.strip()
    if not line:
        return session
    if line == HELP_COMMAND:
        print(HELP_TEXT)
        return session
    if line == VARIABLES_COMMAND:
        print(format_variables(session.variables))
        return session
    if line == RESET_COMMAND:
        print("Cleared variables and ans.")
        return Session()
    if inspecting:
        run_expression(source, session.ans, None)
        return session
    return calculate_line(source, session, run_expression)


@session_history()
def run_repl(run_expression: RunExpression, *, inspecting: bool = False) -> ExitCode:
    """Read and run lines until the user exits.

    ``inspecting`` turns off assignment, for sessions that show tokens or trees.
    """
    session = Session()
    print(VERSION_LABEL)
    print(WELCOME_MESSAGE)
    with tab_completion(
        lambda before: completion_candidates(before, session.variables)
    ):
        while True:
            try:
                source = input(PROMPT)
                if source.strip() in EXIT_COMMANDS:
                    return ExitCode.SUCCESS
                session = run_line(source, session, run_expression, inspecting)
            except ValueError as error:
                print(f"Error: {error}", file=sys.stderr)
            except EOFError:
                print()
                return ExitCode.SUCCESS
            except KeyboardInterrupt:
                print()
