import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def hook_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts" / "install-hooks.sh", tmp_path / "scripts")
    return tmp_path


def test_install_hooks_is_idempotent(hook_repo: Path) -> None:
    for _ in range(2):
        subprocess.run([hook_repo / "scripts" / "install-hooks.sh"], check=True)
    result = subprocess.run(
        ["git", "-C", str(hook_repo), "config", "--local", "--get", "core.hooksPath"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == ".githooks"


@pytest.mark.parametrize("existing", ["configured", "default"])
def test_install_hooks_preserves_existing_hooks(hook_repo: Path, existing: str) -> None:
    if existing == "configured":
        subprocess.run(
            [
                "git",
                "-C",
                str(hook_repo),
                "config",
                "--local",
                "core.hooksPath",
                "other",
            ],
            check=True,
        )
    else:
        hook = hook_repo / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\n")
        hook.chmod(0o755)

    result = subprocess.run(
        [hook_repo / "scripts" / "install-hooks.sh"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "Refusing" in result.stderr


@pytest.mark.parametrize(
    ("failure", "calls", "returncode"),
    [
        ("none", ["format-check", "check"], 0),
        ("format-check", ["format-check"], 1),
        ("check", ["format-check", "check"], 1),
    ],
)
def test_pre_commit_runs_checks(
    tmp_path: Path, failure: str, calls: list[str], returncode: int
) -> None:
    make = tmp_path / "make"
    make.write_text('#!/bin/sh\nprintf "%s\\n" "$1" >> "$CALLS"\n[ "$1" != "$FAIL" ]\n')
    make.chmod(0o755)
    calls_file = tmp_path / "calls"
    env = os.environ | {
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "CALLS": str(calls_file),
        "FAIL": failure,
    }

    result = subprocess.run([ROOT / ".githooks" / "pre-commit"], env=env, check=False)

    assert result.returncode == returncode
    assert calls_file.read_text().splitlines() == calls
