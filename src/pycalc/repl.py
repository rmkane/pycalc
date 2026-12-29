from collections.abc import Callable
from importlib.metadata import version


def run_repl(run_expression: Callable[[str], int]) -> int:
    try:
        import readline  # noqa: F401 - enable input editing and session history
    except ImportError:
        pass

    print(f"pycalc {version('pycalc')}")
    print("Type 'help' for help or 'exit' to quit.")
    while True:
        try:
            line = input("pycalc> ").strip()
            match line:
                case "":
                    continue
                case "exit" | "quit":
                    return 0
                case "help":
                    print("Use +, -, *, /, ^ or ** and parentheses.")
                    print("Example: (2 + 3) ** 2")
                    print("Type exit or quit, or press Ctrl+D to leave.")
                case _:
                    run_expression(line)
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
