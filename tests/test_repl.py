import io
import sys
from importlib.metadata import version

import pytest

from pycalc.cli import main


@pytest.mark.parametrize("args", [["-i"], ["--interactive"]])
def test_session(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = io.StringIO("\nhelp\n1/0\n3+4\nquit\n999\n")
    monkeypatch.setattr(sys, "stdin", stream)
    assert main(args) == 0
    output = capsys.readouterr()
    assert output.out.splitlines()[0] == f"pycalc {version('pycalc')}"
    assert "Example:" in output.out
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
