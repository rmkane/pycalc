# Branches and pull requests

`develop` is the default branch and accepts changes only through pull requests.
`main` holds released code. Releases are [prepared and tagged](releasing.md) there.
Both keep a linear history without merge commits.

## Open a pull request

```sh
git switch develop
git pull --ff-only
git switch -c feat/short-description
# edit, check, and commit
git push -u origin feat/short-description
gh pr create --base develop
```

Run [`make check`](development.md#check-a-change) before committing. Add
user-facing changes to the Unreleased section of the
[changelog](../CHANGELOG.md).

## Keep it up to date

A pull request must pass CI and be up to date with `develop`. If `develop` has
moved on, rebase the branch and push it again.

```sh
git fetch origin
git rebase origin/develop
git push --force-with-lease
```

## Merge it

Merge with **Squash and merge**, the only method allowed. The whole pull request
becomes one commit on `develop`, so open separate pull requests for unrelated
changes.

The title becomes the commit subject and the description becomes its body. Write
both as a Conventional Commit, such as `feat(repl): add variables`, and wrap the
description at 72 characters. GitHub appends the pull request number to the
subject. Remove any `Co-authored-by` lines it adds before confirming.

GitHub deletes its copy of the branch after the merge. Delete your local copy too
and start the next branch from an updated `develop`.

```sh
git switch develop
git pull --ff-only --prune
git branch -D feat/short-description
```

`-D` is needed because the squashed commit is new, so Git does not recognize the
branch as merged.

See [Repository settings](repository-settings.md) for the rules GitHub enforces.

## Dependency updates

Dependabot checks uv dependencies and GitHub Actions weekly. Its pull requests
target `develop` and follow the same rules.
