import json

import pytest

from pycalc.cli import main


def test_tokens(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--tokens", "-sin(pi) ** 2 @"]) == 0
    assert json.loads(capsys.readouterr().out) == [
        "-",
        "sin",
        "(",
        "pi",
        ")",
        "**",
        "2",
        "@",
    ]


@pytest.mark.parametrize("args", [["--ast"], ["-f", "json"]])
def test_tokens_reject_ast_options(args: list[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--tokens", *args, "2"])
    assert exc.value.code == 2
