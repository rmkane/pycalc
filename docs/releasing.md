# Releasing

Releases are prepared and tagged on `main`. Bring it up to date with `develop`,
commit the new version there, and push both branches together so they stay
identical. CI builds the published packages from the tag.

## Before the first release

Install the [GitHub CLI](https://cli.github.com/) and run `gh auth login` with
an account that can push to this repository. Pushing the release commit to
`develop` also needs the [ruleset bypass](repository-settings.md#release-bypass).

## Prepare the version

Start on `main` with everything from `develop`.

```sh
git fetch origin
git switch main
git merge --ff-only origin/develop
uv version --bump minor --dry-run
```

Choose a patch bump for fixes, a minor bump for compatible features, or a major
bump for breaking changes. Before 1.0, use a minor bump for breaking changes too.

1. Review the proposed version, then omit `--dry-run` to apply it.
2. In the [changelog](../CHANGELOG.md), move the unreleased entries under a
   heading such as `## 0.2.0 - 2027-01-05`. Leave an empty Unreleased section
   above it.
3. Update the version in the install commands in the [README](../README.md) and
   the [Python API](python-api.md#install-the-library) article.
4. Run `make check` and `make dist-check`.
5. Commit `pyproject.toml`, `uv.lock`, the changelog, and both articles with a
   message such as `chore(release): prepare v0.2.0`.

Push the commit to both branches in one step.

```sh
git push --atomic origin main main:develop
```

`--atomic` updates both branches or neither. If a pull request reached `develop`
in the meantime, the push fails. Run `git fetch origin`, then
`git rebase origin/develop`, and push again.

## Publish the release

Wait for CI to pass on `main`, then run `make release` there. You do not need
to create or check out the tag yourself. The command:

1. Checks that `main` is clean, pushed, included in `develop`, and passing in CI,
   and that the changelog has a dated section for the version.
2. Asks before creating and pushing the version tag.
3. Waits for CI to test the tag and build the wheel and source archive.
4. Attaches both files to a draft release, with the changelog section as notes.

Review the draft on the GitHub Releases page and edit its notes if needed. Then
make it public and return to daily work.

```sh
make publish
git switch develop
git pull --ff-only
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
[Build and audit](development.md#build-and-audit) for the related commands.
