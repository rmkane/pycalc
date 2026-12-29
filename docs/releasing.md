# Releasing

Changes reach `develop` through [pull requests](development.md#branches-and-pull-requests),
including the version bump for a release. The release itself happens on `main`,
which moves forward to match `develop` before its commit is tagged. CI builds the
published packages from that tag.

## Before the first release

Install the [GitHub CLI](https://cli.github.com/) and run `gh auth login` with
an account that can push to this repository.

## Prepare the version

The project version lives in `pyproject.toml`. Run `make version` to display
the installed version shared by the CLI and REPL. Use `uv version --short` to
read the project version directly.

Record user-facing changes under Unreleased in the [changelog](../CHANGELOG.md)
as you make them. When preparing a release, choose a patch bump for fixes, a
minor bump for compatible features, or a major bump for breaking changes.
Before 1.0, use a minor bump for breaking changes too.

Start a release branch from an up-to-date `develop`.

```sh
git switch develop
git pull --ff-only
git switch -c release/v0.2.0
uv version --bump minor --dry-run
```

1. Review the proposed version, then omit `--dry-run` to apply it.
2. Move the unreleased entries under a heading such as `## 0.2.0 - 2027-01-05`.
   Leave an empty Unreleased section above it.
3. Update the version in the [README](../README.md) install command.
4. Run `make check` and `make dist-check`.
5. Commit `pyproject.toml`, `uv.lock`, the changelog, and the README.
6. Open a pull request into `develop` and merge it after CI passes.

Do not commit the version bump directly to `main`. `develop` would lack that
commit, and the fast-forward merge in the next release would fail.

## Publish the release

Bring `main` up to date with `develop` and wait for its CI run to pass.

```sh
git switch develop
git pull --ff-only
git switch main
git pull --ff-only
git merge --ff-only develop
git push
```

Then run `make release` from `main`. You do not need to create or check out
the tag yourself. The command:

1. Checks that `main` is clean, pushed, and passing in CI, and that the
   changelog has a dated section for the version.
2. Asks before creating and pushing the version tag.
3. Waits for CI to test the tag and build the wheel and source archive.
4. Attaches both files to a draft release, with the changelog section as notes.

Review the draft on the GitHub Releases page and edit its notes if needed. Then
make it public and return to daily work.

```sh
make publish
git switch develop
```

`make publish` publishes the draft for the current project version. It is the
same as selecting **Publish release** on GitHub or running this command with
the release's tag.

```sh
gh release edit v0.2.0 --draft=false
```

## Recover from a failure

If a step fails after the tag is pushed, run `make release` again before
changing the project version. It skips tagging and resumes from any branch.
It stops if the version already has a draft or published release, so delete an
unwanted draft first.

Do not move a published tag. If the release itself is wrong, fix the problem
and release a new patch version.

## Build the packages locally

CI builds the published files, so this is only for inspection. Check out the
tag to build the exact released code into `dist/`.

```sh
git switch --detach v0.1.0
make dist-check
git switch develop
```

The wheel (`.whl`) installs without a build step on any operating system. The
source archive (`.tar.gz`) is built when someone installs it. See
[Additional checks](development.md#additional-checks) for what `make dist-check`
verifies.
