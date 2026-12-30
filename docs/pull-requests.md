# Branches and pull requests

`develop` is the default branch and accepts changes only through pull requests.
`main` holds released code. It catches up to `develop` at each
[release](releasing.md) and is tagged there.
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

### Clean up every merged branch

This optional alias deletes all local branches whose GitHub branch is gone.

```sh
git config --global alias.tidy '!git fetch --prune && git for-each-ref --format "%(refname:short) %(upstream:track)" refs/heads | awk "\$2 == \"[gone]\" {print \$1}" | xargs git branch -D'
```

Run it from `develop` after merging.

```sh
git switch develop
git pull --ff-only
git tidy
```

It keeps branches that were never pushed or are still on GitHub. A branch also
counts as gone if its pull request was closed and the branch deleted without
merging. To preview, run `git fetch --prune`, then look for `gone` in the output
of `git branch -vv`. To restore a branch, use the hash that Git prints when
deleting it, as in `git branch feat/short-description a1b2c3d`.

See [Repository settings](repository-settings.md) for the rules GitHub enforces.

## Dependency updates

Dependabot checks uv dependencies and GitHub Actions weekly. Its pull requests
target `develop` and follow the same rules.
