import sys
from unittest.mock import Mock

import pytest

from pycalc.completion import find_matches, tab_completion
from pycalc.functions import FUNCTIONS
from pycalc.repl import COMMANDS, completion_candidates


def test_find_matches() -> None:
    assert find_matches("a", ["atan(", "sin(", "abs("]) == ["abs(", "atan("]
    assert find_matches("x", ["sin("]) == []


def test_candidates_include_variables_and_open_functions() -> None:
    names = set(completion_candidates("2 * ", {"radius": 5}))
    assert {"pi", "ans", "radius"} <= names
    assert {f"{name}(" for name in FUNCTIONS} <= names
    assert not COMMANDS & names


@pytest.mark.parametrize("before", ["", "  "])
def test_commands_complete_only_as_first_word(before: str) -> None:
    assert set(completion_candidates(before, {})) >= COMMANDS


@pytest.fixture
def readline(monkeypatch: pytest.MonkeyPatch) -> Mock:
    fake = Mock(__doc__="GNU readline")
    monkeypatch.setitem(sys.modules, "readline", fake)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    return fake


@pytest.mark.parametrize(
    ("doc", "binding"),
    [
        ("GNU readline", "tab: complete"),
        ("Importing this module enables libedit", "bind ^I rl_complete"),
        (None, "tab: complete"),
    ],
)
def test_binding_and_cleanup(readline: Mock, doc: str | None, binding: str) -> None:
    readline.__doc__ = doc
    previous = readline.get_completer.return_value
    with tab_completion(lambda before: []):
        readline.parse_and_bind.assert_called_once_with(binding)
    readline.set_completer.assert_called_with(previous)


def test_completer_passes_text_before_the_word(readline: Mock) -> None:
    readline.get_line_buffer.return_value = "2 * s"
    readline.get_begidx.return_value = 4
    seen: list[str] = []

    def candidates(before: str) -> list[str]:
        seen.append(before)
        return ["sin(", "pi", "sqrt("]

    with tab_completion(candidates):
        complete = readline.set_completer.call_args.args[0]
        assert [complete("s", state) for state in range(3)] == ["sin(", "sqrt(", None]
    assert set(seen) == {"2 * "}


def test_no_completion_without_a_terminal(
    readline: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    with tab_completion(lambda before: []):
        pass
    readline.set_completer.assert_not_called()
