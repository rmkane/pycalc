import io
import sys

import pytest

from pycalc.cli import main


@pytest.mark.parametrize("args", [["-2^2"], ["-2", "^", "2"], ["--", "-2^2"]])
def test_arguments(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(args) == 0
    assert capsys.readouterr().out == "-4\n"


def test_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("2 + 3\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "5\n"


@pytest.mark.parametrize("source", ["1 / 0", "(2"])
def test_error(source: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([source]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert output.err.startswith("Error: ")


def test_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    assert "usage: pycalc" in capsys.readouterr().out


@pytest.mark.parametrize("args", [[], ["-i"], ["--interactive"]])
def test_session(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = io.StringIO("\nhelp\n1/0\n3+4\nquit\n999\n")
    monkeypatch.setattr(stream, "isatty", lambda: not args)
    monkeypatch.setattr(sys, "stdin", stream)
    assert main(args) == 0
    output = capsys.readouterr()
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


def test_interactive_rejects_expression() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["-i", "2+2"])
    assert exc.value.code == 2
