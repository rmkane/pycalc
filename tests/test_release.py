import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "release.py"
CHANGELOG = """\
# Changelog

## Unreleased

- Later

## 0.2.0 - 2027-01-05

### Added

- Second

## 0.1.0 - 2026-12-29

- First
"""


@pytest.fixture
def release() -> ModuleType:
    spec = importlib.util.spec_from_file_location("release", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("version", "expected"),
    [("0.2.0", "### Added\n\n- Second\n"), ("0.1.0", "- First\n")],
)
def test_release_notes(release: ModuleType, version: str, expected: str) -> None:
    assert release.release_notes(CHANGELOG, version) == expected


@pytest.mark.parametrize("version", ["0.3.0", "0.1", "Unreleased"])
def test_release_requires_dated_section(release: ModuleType, version: str) -> None:
    with pytest.raises(SystemExit, match="dated section"):
        release.release_notes(CHANGELOG, version)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"branch": "develop"}, "Switch to main"),
        ({"status": " M README.md"}, "Commit or stash"),
        ({"origin/main": "other"}, "differ"),
        ({"rev-list": "1"}, "develop lacks"),
        ({"run": "failure"}, "CI has not passed"),
        ({"run": ""}, "CI has not passed"),
        ({}, None),
    ],
)
def test_check_ready(
    release: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    change: dict[str, str],
    message: str | None,
) -> None:
    ready = {"branch": "main", "status": "", "HEAD": "abc", "origin/main": "abc"}
    state = ready | {"rev-list": "0", "run": "success"} | change

    def capture(*command: str) -> str:
        return state[command[2] if command[1] == "rev-parse" else command[1]]

    monkeypatch.setattr(release, "capture", capture)
    monkeypatch.setattr(release, "run", lambda *command: None)
    if message is None:
        release.check_ready()
        return
    with pytest.raises(SystemExit, match=message):
        release.check_ready()


def test_declining_does_not_tag(
    release: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    commands: list[tuple[str, ...]] = []
    monkeypatch.setattr("builtins.input", lambda prompt: "")
    monkeypatch.setattr(release, "run", lambda *command: commands.append(command))
    with pytest.raises(SystemExit, match="cancelled"):
        release.push_tag("v9.9.9")
    assert not commands


@pytest.mark.parametrize(
    ("action", "status", "message"),
    [
        ("draft", "published", "already published"),
        ("draft", "draft", "already has a draft"),
        ("publish", "published", "already published"),
        ("publish", "", "has no draft"),
    ],
)
def test_refuse_wrong_release_status(
    release: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
    status: str,
    message: str,
) -> None:
    commands: list[tuple[str, ...]] = []
    monkeypatch.setattr(release, "project_version", lambda: "9.9.9")
    monkeypatch.setattr(release, "release_status", lambda tag: status)
    monkeypatch.setattr(release, "run", lambda *command: commands.append(command))
    with pytest.raises(SystemExit, match=message):
        getattr(release, action)()
    assert not commands


def test_publish_draft(release: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[tuple[str, ...]] = []
    monkeypatch.setattr(release, "project_version", lambda: "9.9.9")
    monkeypatch.setattr(release, "release_status", lambda tag: "draft")
    monkeypatch.setattr(release, "run", lambda *command: commands.append(command))
    release.publish()
    assert commands == [("gh", "release", "edit", "v9.9.9", "--draft=false")]
