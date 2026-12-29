"""Draft or publish the GitHub release for the current project version."""

import argparse
import subprocess
import tempfile
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = "ci.yml"
POLL_ATTEMPTS = 20
POLL_SECONDS = 3


def run(*command: str, stdin: str | None = None) -> None:
    subprocess.run(command, cwd=ROOT, check=True, text=True, input=stdin)


def capture(*command: str) -> str:
    result = subprocess.run(
        command, cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE
    )
    return result.stdout.strip()


def release_notes(changelog: str, version: str) -> str:
    """Return the body of the dated changelog section for a version."""
    for section in changelog.split("\n## ")[1:]:
        heading, _, body = section.partition("\n")
        if heading.startswith(f"{version} - ") and body.strip():
            return body.strip() + "\n"
    raise SystemExit(f"CHANGELOG.md needs a dated section for {version}")


def check_ready() -> None:
    """Refuse to tag anything except the tested tip of the remote main branch."""
    if capture("git", "branch", "--show-current") != "main":
        raise SystemExit("Switch to main before tagging a release")
    if capture("git", "status", "--porcelain"):
        raise SystemExit("Commit or stash changes before tagging a release")
    run("git", "fetch", "--quiet", "origin", "main", "develop")
    commit = capture("git", "rev-parse", "HEAD")
    if commit != capture("git", "rev-parse", "origin/main"):
        raise SystemExit("Local main and origin/main differ. Push or pull first")
    if capture("git", "rev-list", "--count", "origin/develop..HEAD") != "0":
        raise SystemExit("develop lacks commits from main. See docs/releasing.md")
    conclusion = capture(
        *("gh", "run", "list", "--workflow", WORKFLOW, "--branch", "main"),
        *("--commit", commit, "--json", "conclusion", "--jq", ".[0].conclusion"),
    )
    if conclusion != "success":
        raise SystemExit("CI has not passed for this commit on main")


def push_tag(tag: str) -> None:
    if input(f"Tag this commit as {tag} and push it? [y/N] ").lower() != "y":
        raise SystemExit("Release cancelled")
    # A tag left by a failed push is reused only if it names this commit.
    if tag not in capture("git", "tag", "--points-at", "HEAD").splitlines():
        run("git", "tag", "-a", tag, "-m", tag)
    run("git", "push", "origin", f"refs/tags/{tag}")


def find_tag_run(tag: str) -> str:
    """Wait for GitHub to register the workflow run started by the tag."""
    for _ in range(POLL_ATTEMPTS):
        run_id = capture(
            *("gh", "run", "list", "--workflow", WORKFLOW, "--branch", tag),
            *("--json", "databaseId", "--jq", ".[0].databaseId"),
        )
        if run_id:
            return run_id
        time.sleep(POLL_SECONDS)
    raise SystemExit(f"No CI run found for {tag}. Run make release again later")


def draft_release(tag: str, notes: str) -> None:
    run_id = find_tag_run(tag)
    run("gh", "run", "watch", run_id, "--exit-status")
    with tempfile.TemporaryDirectory() as directory:
        run("gh", "run", "download", run_id, "-n", f"pycalc-{tag}", "-D", directory)
        files = sorted(str(path) for path in Path(directory).iterdir())
        run(
            *("gh", "release", "create", tag, *files, "--draft", "--verify-tag"),
            *("--title", tag, "--notes-file", "-"),
            stdin=notes,
        )


def project_version() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(project["project"]["version"])


def release_status(tag: str) -> str:
    """Return "draft", "published", or an empty string if there is no release."""
    status = 'if .isDraft then "draft" else "published" end'
    return capture(
        *("gh", "release", "list", "--limit", "100", "--json", "tagName,isDraft"),
        *("--jq", f'.[] | select(.tagName == "{tag}") | {status}'),
    )


def draft() -> None:
    """Tag the version if needed, then draft its release."""
    version = project_version()
    tag = f"v{version}"
    status = release_status(tag)
    if status == "published":
        raise SystemExit(f"{tag} is already published. Bump the version first")
    if status:
        raise SystemExit(f"{tag} already has a draft. Publish or delete it first")
    if not capture("git", "ls-remote", "origin", f"refs/tags/{tag}"):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        release_notes(changelog, version)
        check_ready()
        push_tag(tag)
    run("git", "fetch", "--quiet", "origin", "tag", tag)
    notes = release_notes(capture("git", "show", f"{tag}:CHANGELOG.md"), version)
    draft_release(tag, notes)
    print(f"Drafted {tag}. Review it on GitHub, then run make publish.")


def publish() -> None:
    """Make the reviewed draft public."""
    tag = f"v{project_version()}"
    status = release_status(tag)
    if status == "published":
        raise SystemExit(f"{tag} is already published")
    if not status:
        raise SystemExit(f"{tag} has no draft. Run make release first")
    run("gh", "release", "edit", tag, "--draft=false")
    print(f"Published {tag}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("draft", "publish"))
    action = parser.parse_args().action
    try:
        draft() if action == "draft" else publish()
    except subprocess.CalledProcessError as error:
        command = " ".join(error.cmd[:3])
        raise SystemExit(f"Release stopped: {command} failed") from error


if __name__ == "__main__":
    main()
