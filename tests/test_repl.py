import io
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

from pycalc.cli import main
from pycalc.functions import CONSTANTS, FUNCTIONS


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
