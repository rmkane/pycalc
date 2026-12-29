import io
import runpy
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

from pycalc.cli import main
from pycalc.exit_codes import ExitCode


@pytest.mark.parametrize("args", [["-2^2"], ["-2", "^", "2"], ["--", "-2^2"]])
def test_arguments(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(args) == 0
    assert capsys.readouterr().out == "-4\n"


@pytest.mark.parametrize("terminal", [True, False])
def test_missing_expression(
    terminal: bool, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = io.StringIO("3*2" if terminal else "  \n")
    monkeypatch.setattr(stream, "isatty", lambda: terminal)
    monkeypatch.setattr(sys, "stdin", stream)
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
    output = capsys.readouterr()
    assert not output.out
    assert "usage: pycalc" in output.err
    assert "'3*2'" in output.err
    assert "-i" in output.err


def test_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("2 + 3\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "5\n"


@pytest.mark.parametrize("source", ["1 / 0", "(2", ""])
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


def test_interactive_rejects_expression() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["-i", "2+2"])
    assert exc.value.code == 2


def test_negative_operand(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2", "+", "-3^2"]) == 0
    assert capsys.readouterr().out == "-7\n"


def test_unknown_option(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--bogus"])
    assert exc.value.code == ExitCode.USAGE
    assert "--bogus" in capsys.readouterr().err


@pytest.mark.parametrize("flag", ["-V", "--version"])
def test_version(flag: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main([flag])
    assert exc.value.code == 0
    assert capsys.readouterr().out == f"pycalc {version('pycalc')}\n"


def test_module_import_does_not_start_cli(capsys: pytest.CaptureFixture[str]) -> None:
    namespace = runpy.run_module("pycalc.__main__")
    assert namespace["main"] is main
    assert capsys.readouterr() == ("", "")


def test_module_version(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["pycalc", "--version"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("pycalc", run_name="__main__")
    assert exc.value.code == 0
    assert capsys.readouterr().out == f"pycalc {version('pycalc')}\n"


@pytest.mark.parametrize("args", [["-2 + * 3"], ["--", "-2", "+", "*", "3"]])
def test_signed_diagnostic(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(args) == 1
    output = capsys.readouterr()
    assert not output.out
    assert output.err.endswith("line 1, column 6\n-2 + * 3\n     ^\n")


def test_multiline_diagnostic(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("1 +\n\t* 3\n"))
    assert main([]) == 1
    assert capsys.readouterr().err.endswith(
        "line 2, column 2\n        * 3\n        ^\n"
    )


def test_deep_expression(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["+" * (sys.getrecursionlimit() + 1) + "1"]) == 1
    assert "too deeply nested" in capsys.readouterr().err


def test_undisplayable_integer(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["10^5000"]) == 1
    assert capsys.readouterr() == (
        "",
        "Error: integer result is too long to display\n",
    )


def test_mismatched_brackets(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["([4+2)-8]*9"]) == 1
    assert capsys.readouterr().err == (
        "Error: expected ']' but got ')' at line 1, column 6\n([4+2)-8]*9\n     ^\n"
    )


@pytest.mark.parametrize("source", ["-[17] // 5", "-{17} // 5"])
def test_signed_group(source: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([source]) == 0
    assert capsys.readouterr().out == "-4\n"


def test_ast_precedence(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--ast", "2", "+", "3 * 4"]) == 0
    assert capsys.readouterr().out == (
        'BinaryNode("+")\n'
        "├── LiteralNode(2)\n"
        '└── BinaryNode("*")\n'
        "    ├── LiteralNode(3)\n"
        "    └── LiteralNode(4)\n"
    )


def test_ast_skips_evaluation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--ast", "-[1+2]/0"]) == 0
    assert capsys.readouterr().out == (
        'BinaryNode("/")\n'
        '├── UnaryNode("-")\n'
        '│   └── BinaryNode("+")\n'
        "│       ├── LiteralNode(1)\n"
        "│       └── LiteralNode(2)\n"
        "└── LiteralNode(0)\n"
    )


def test_ast_diagnostic(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--ast", "  -2 + *"]) == 1
    assert "column 8" in capsys.readouterr().err


@pytest.mark.parametrize("args", [["--ast"], ["--ast", "-i"]])
def test_ast_from_stream(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("3.5\n"))
    assert main(args) == 0
    assert "LiteralNode(3.5)" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["--format", "json"], ["--ast", "-f", "invalid"]])
def test_invalid_format_usage(args: list[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2


def test_ast_format_flag(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--ast", "--format", "sexpr", "-2/0"]) == 0
    assert capsys.readouterr().out == "(/ (- 2) 0)\n"


def test_output_overwrites_after_success(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "result file.txt"
    path.write_text("old contents")
    assert main(["5", "-", "2", "-o", str(path)]) == 0
    assert path.read_bytes() == b"3\n"
    assert capsys.readouterr() == ("", "")


def test_ast_file_from_pipe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "tree.txt"
    monkeypatch.setattr(sys, "stdin", io.StringIO("1 / 0"))
    assert main(["--ast", "--output", str(path)]) == 0
    assert path.read_text(encoding="utf-8") == (
        'BinaryNode("/")\n├── LiteralNode(1)\n└── LiteralNode(0)\n'
    )
    assert capsys.readouterr() == ("", "")


def test_explicit_streams(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stream = io.StringIO("2 + 3")
    monkeypatch.setattr(stream, "isatty", lambda: True)
    monkeypatch.setattr(sys, "stdin", stream)
    assert main(["--ast", "-f", "sexpr", "-", "-o", "-"]) == 0
    assert capsys.readouterr().out == "(+ 2 3)\n"


@pytest.mark.parametrize("expression", ["2 +", "1 / 0"])
def test_error_preserves_file(
    expression: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "result"
    path.write_text("keep")
    assert main(["-o", str(path), expression]) == 1
    assert path.read_text() == "keep"
    output = capsys.readouterr()
    assert not output.out
    assert output.err.startswith("Error:")


def test_output_failure(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-o", str(tmp_path), "2"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert str(tmp_path) in output.err


def test_repl_rejects_file(tmp_path: Path) -> None:
    path = tmp_path / "result"
    with pytest.raises(SystemExit) as exc:
        main(["-i", "-o", str(path)])
    assert exc.value.code == 2
    assert not path.exists()
