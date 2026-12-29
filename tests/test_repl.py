import io
import sys
from collections.abc import Callable
from importlib.metadata import version
from pathlib import Path

import pytest

from pycalc.cli import main
from pycalc.functions import CONSTANTS, FUNCTIONS
from pycalc.repl import RESERVED_NAMES


@pytest.mark.parametrize("args", [["-i"], ["--interactive"]])
def test_session(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = io.StringIO("\nhelp\n1/0\n3+4\nquit\n999\n")
    monkeypatch.setattr(sys, "stdin", stream)
    assert main(args) == 0
    output = capsys.readouterr()
    assert output.out.splitlines()[0] == f"pycalc {version('pycalc')}"
    assert "Examples:" in output.out
    assert all(name in output.out for name in (*CONSTANTS, *FUNCTIONS))
    assert "Error: division by zero" in output.err
    assert "pycalc> 7\n" in output.out
    assert "999" not in output.out


@pytest.mark.parametrize("end", ["exit", EOFError()])
def test_interrupt_and_exit(
    end: str | EOFError, capsys: pytest.CaptureFixture[str]
) -> None:
    from unittest.mock import patch

    with patch("builtins.input", side_effect=[KeyboardInterrupt(), "6*7", end]):
        assert main(["-i"]) == 0
    assert "42\n" in capsys.readouterr().out


def test_recover_from_syntax_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("  3 +\n3 + 1\nexit\n"))
    assert main(["-i"]) == 0
    output = capsys.readouterr()
    assert "column 6\n  3 +\n     ^" in output.err
    assert "pycalc> 4\n" in output.out


def test_answer_survives_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        sys, "stdin", io.StringIO("ans\n0\nans + 4\nsqrt(-1)\n-sqrt(ans)\nexit\n")
    )
    assert main(["-i"]) == 0
    output = capsys.readouterr()
    assert "previous result" in output.err
    assert "pycalc> -2.0" in output.out


def test_history(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from unittest.mock import Mock

    from pycalc.history import session_history

    fake = Mock()
    monkeypatch.setitem(sys.modules, "readline", fake)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    path = tmp_path / "history"
    path.write_text("1+2\n")
    monkeypatch.setenv("PYCALC_HISTORY", str(path))
    with session_history():
        fake.read_history_file.assert_called_once_with(str(path))
    fake.write_history_file.assert_called_once_with(str(path))
    monkeypatch.setenv("PYCALC_HISTORY", str(tmp_path / "missing" / "history"))
    with session_history():
        pass
    fake.write_history_file.assert_called_once()
    monkeypatch.setenv("PYCALC_HISTORY", str(tmp_path))
    with session_history():
        pass
    fake.write_history_file.assert_called_once()
    fresh = tmp_path / "fresh"
    monkeypatch.setenv("PYCALC_HISTORY", str(fresh))
    with session_history():
        pass
    fake.read_history_file.assert_called_once()
    fake.write_history_file.assert_called_with(str(fresh))


@pytest.mark.parametrize("available", [True, False])
def test_line_editing_without_persistence(
    available: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    from unittest.mock import Mock, patch

    from pycalc.history import session_history

    fake = Mock() if available else None
    monkeypatch.setitem(sys.modules, "readline", fake)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setenv("PYCALC_HISTORY", "")
    with (
        patch("builtins.__import__", wraps=__import__) as importer,
        session_history(),
    ):
        pass
    assert "readline" in [call.args[0] for call in importer.call_args_list]
    if fake:
        fake.read_history_file.assert_not_called()
        fake.write_history_file.assert_not_called()


type Session = Callable[..., tuple[list[str], str]]


@pytest.fixture
def session(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Session:
    def run(*lines: str, args: tuple[str, ...] = ()) -> tuple[list[str], str]:
        """Return the printed answers, without the banner, and the errors."""
        monkeypatch.setattr(sys, "stdin", io.StringIO("\n".join(lines) + "\n"))
        assert main(["-i", *args]) == 0
        output = capsys.readouterr()
        printed = output.out.replace("pycalc> ", "").splitlines()
        return [line for line in printed[2:] if line], output.err

    return run


def test_variables(session: Session) -> None:
    answers, errors = session("r = 5", "r^2", "side_2=r - 1", "hypot(r, side_2 - 4)")
    assert answers == ["5", "25", "4", "5.0"]
    assert not errors


def test_reassign_from_own_value_and_answer(session: Session) -> None:
    answers, _ = session("x = 2", "x = x * 3", "10 + 1", "y = ans", "x + y")
    assert answers == ["2", "6", "11", "11", "17"]


def test_negative_variable_keeps_its_sign_in_a_power(session: Session) -> None:
    assert session("n = -5", "n^2", "-n")[0] == ["-5", "25", "5"]


def test_assignment_updates_answer(session: Session) -> None:
    assert session("r = 5", "ans * 2")[0] == ["5", "10"]


def test_failed_assignment_keeps_old_value(session: Session) -> None:
    answers, errors = session("r = 5", "r = 1/0", "r = ", "r = 2 +", "r")
    assert answers == ["5", "5"]
    assert "division by zero" in errors


@pytest.mark.parametrize("name", sorted(RESERVED_NAMES))
def test_reserved_names(session: Session, name: str) -> None:
    answers, errors = session(f"{name} = 1", "2 + 2")
    assert answers == ["4"]
    assert f"{name!r} is a built-in name" in errors


@pytest.mark.parametrize("target", ["", "2x", "a b", "f(x)", "x +", "é", "1"])
def test_invalid_assignment_target(session: Session, target: str) -> None:
    answers, errors = session(f"{target} = 1")
    assert not answers
    assert f"cannot assign to {target!r}" in errors


def test_assignment_error_column_matches_typed_line(session: Session) -> None:
    _, errors = session("r = 2 + * 3")
    assert "line 1, column 9\n" in errors
    assert errors.endswith("\n" + " " * 8 + "^\n")


def test_double_equals_is_not_assignment(session: Session) -> None:
    answers, errors = session("r == 5", "r")
    assert not answers
    assert "got '='" in errors
    assert "unassigned variable 'r'" in errors


def test_list_and_reset_variables(session: Session) -> None:
    answers, errors = session(
        "vars", "r = 5", "h = 2.5", "vars", "reset", "vars", "r", "ans"
    )
    empty = "No variables. Assign one with r = 5."
    assert answers == [
        *(empty, "5", "2.5", "r = 5", "h = 2.5"),
        *("Cleared variables and ans.", empty),
    ]
    assert "unassigned variable 'r'" in errors
    assert "ans requires a previous result" in errors


def test_inspection_does_not_assign(session: Session) -> None:
    assert session("r = 5", args=("--tokens",))[0] == ['["r", "=", "5"]']
    answers, errors = session("r = 5", args=("--ast",))
    assert not answers
    assert "unknown name 'r'" in errors


@pytest.mark.parametrize("args", [["r = 5"], ["--lines"]])
def test_assignment_only_works_at_the_prompt(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("r = 5\n"))
    assert main(args) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "unknown name 'r'" in output.err


def test_unassigned_variable(session: Session) -> None:
    answers, errors = session("a = 1", "a*c", "c(2)")
    assert answers == ["1"]
    assert "unassigned variable 'c' at line 1, column 3\na*c\n  ^" in errors
    assert "unknown function 'c' at line 1, column 1" in errors
