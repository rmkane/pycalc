import errno
import io
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from pycalc.cli import main
from pycalc.limits import MAX_SOURCE_CHARS

COMMAND = [sys.executable, "-m", "pycalc"]


def test_pipeline() -> None:
    run = subprocess.run(
        [*COMMAND, "--ast", "-f", "sexpr", "-", "-o", "-"],
        input="-2 / 0",
        capture_output=True,
        text=True,
        check=True,
    )
    assert run.stdout == "(/ (- 2) 0)\n"
    assert not run.stderr


def test_closed_pipe() -> None:
    reader, writer = os.pipe()
    os.close(reader)
    with os.fdopen(writer, "wb") as sink:
        run = subprocess.run([*COMMAND, "1+1"], stdout=sink, stderr=subprocess.PIPE)
    assert run.returncode == 1
    assert not run.stderr


def test_broken_pipe_handler() -> None:
    with (
        patch("pycalc.cli._dispatch", side_effect=BrokenPipeError),
        patch("os.dup2") as redirect,
        patch("sys.stdout.fileno", return_value=1),
    ):
        assert main(["1"]) == 1
    redirect.assert_called_once()


@pytest.mark.parametrize(
    ("platform", "code", "closed_pipe"),
    [
        ("win32", errno.EINVAL, True),
        ("win32", errno.ENOSPC, False),
        ("linux", errno.EINVAL, False),
    ],
)
def test_stdout_flush_failure(
    platform: str, code: int, closed_pipe: bool, capsys: pytest.CaptureFixture[str]
) -> None:
    with (
        patch.object(sys, "platform", platform),
        patch.object(sys.stdout, "flush", side_effect=OSError(code, "flush failed")),
        patch.object(sys.stdout, "fileno", return_value=1),
        patch("os.dup2") as redirect,
    ):
        assert main(["1"]) == 1
    if closed_pipe:
        redirect.assert_called_once()
        assert not capsys.readouterr().err
    else:
        redirect.assert_not_called()
        assert "flush failed" in capsys.readouterr().err


def test_interrupt() -> None:
    with patch("sys.stdin.read", side_effect=KeyboardInterrupt):
        assert main(["-"]) == 130


def test_bounded_stdin(monkeypatch: pytest.MonkeyPatch) -> None:
    stream = io.StringIO("1" * (MAX_SOURCE_CHARS * 2))
    monkeypatch.setattr(sys, "stdin", stream)
    assert main(["-"]) == 1
    assert stream.tell() == MAX_SOURCE_CHARS + 1


def test_failed_replace_preserves_output(tmp_path: Path) -> None:
    result = tmp_path / "answer"
    result.write_text("original")
    with patch.object(Path, "replace", side_effect=PermissionError("denied")):
        assert main(["3", "-o", str(result)]) == 1
    assert result.read_text() == "original"
    assert list(tmp_path.iterdir()) == [result]


@pytest.mark.skipif(os.name == "nt", reason="Windows may require symlink privileges")
def test_no_symlink_replacement(tmp_path: Path) -> None:
    target = tmp_path / "target"
    target.write_text("keep")
    link = tmp_path / "link"
    link.symlink_to(target)
    assert main(["4", "-o", str(link)]) == 1
    assert link.is_symlink() and target.read_text() == "keep"
