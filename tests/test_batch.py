import io
import json
import sys
from pathlib import Path

import pytest

from pycalc.cli import main
from pycalc.limits import MAX_SOURCE_CHARS


def test_lines(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("0\n\n1/0\nsqrt(9)\n"))
    assert main(["--lines"]) == 1
    output = capsys.readouterr()
    assert output.out == "0\n3.0\n"
    assert "input line 3" in output.err


def test_jsonl(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("1+2\nans\n(-1)^.5\n"))
    assert main(["--lines", "-f", "jsonl", "-"]) == 1
    rows = [json.loads(row) for row in capsys.readouterr().out.splitlines()]
    assert rows[0] == {"line": 1, "result": 3}
    assert rows[1]["line"] == 2 and "ans" in rows[1]["error"]
    assert rows[2]["line"] == 3 and "fractional power" in rows[2]["error"]


def test_jsonl_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("log(e)"))
    output = tmp_path / "results.jsonl"
    assert main(["--lines", "-f", "jsonl", "-o", str(output)]) == 0
    assert json.loads(output.read_text()) == {"line": 1, "result": 1}


def test_long_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("9" * (MAX_SOURCE_CHARS * 2) + "\n5"))
    assert main(["--lines"]) == 1
    assert capsys.readouterr().out == "5\n"


@pytest.mark.parametrize(
    "args",
    [
        ["--lines", "--ast"],
        ["--lines", "-i"],
        ["--lines", "2"],
        ["--lines", "-f", "json"],
        ["-f", "jsonl"],
    ],
)
def test_incompatible_modes(args: list[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2


def test_plain_batch_preserves_existing_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    destination = tmp_path / "old.txt"
    destination.write_text("original")
    monkeypatch.setattr(sys, "stdin", io.StringIO("1\n1/0\n3\n"))
    assert main(["--lines", "-o", str(destination)]) == 1
    assert destination.read_text() == "original"


@pytest.mark.parametrize("args", [["--lines"], ["--lines", "-f", "jsonl"]])
def test_readable_limit_errors(
    args: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    nested = "+" * (sys.getrecursionlimit() + 1) + "1"
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"{nested}\n10^5000\n"))
    assert main(args) == 1
    output = capsys.readouterr()
    messages = [
        "expression is too deeply nested",
        "integer result is too long to display",
    ]
    assert output.err.splitlines() == [
        f"Error on input line {line}: {message}"
        for line, message in enumerate(messages, start=1)
    ]
    if "jsonl" in args:
        rows = [json.loads(row) for row in output.out.splitlines()]
        assert [row["error"] for row in rows] == messages
