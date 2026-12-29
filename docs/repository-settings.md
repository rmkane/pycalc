# Repository settings

These GitHub settings live outside the code, so record changes to them here.
They support the [branch workflow](development.md#branches-and-pull-requests)
and the [release steps](releasing.md).

## Branches

| Branch | Purpose |
| --- | --- |
| `develop` | Default branch. Pull requests merge here. |
| `main` | Released code. Releases are prepared and tagged here. |
| `coverage-badge` | Coverage data written by CI. Do not edit it by hand. |

Making `develop` the default means new pull requests target it, `Closes #12`
closes an issue on merge, and Dependabot reads its configuration from there.

## Rulesets

Find these under **Settings > Rules > Rulesets**. Each ruleset names its branch
directly instead of targeting the default branch, so changing the default does
not move the protection.

| Rule | `develop` | `main` |
| --- | --- | --- |
| Restrict deletions | Yes | Yes |
| Block force pushes | Yes | Yes |
| Require linear history | Yes | Yes |
| Require a pull request | Yes, with no approvals | No |
| Allowed merge method | Rebase | Not applicable |
| Require status checks | Yes | No |
| Require branches to be up to date | Yes | No |
| Bypass list | Repository admin | Empty |

### Release bypass

A release commit is made on `main` and must reach `develop` unchanged. A pull
request cannot do that, because GitHub gives rebased commits new hashes and the
branches would diverge. The admin bypass on `develop` allows the direct push in
the [release steps](releasing.md#prepare-the-version).

Use the bypass only for that push. It skips every rule on `develop`, so a
mistaken direct push or force push would also succeed.

## Required checks

The `develop` ruleset requires these jobs from the
[CI workflow](../.github/workflows/ci.yml), with GitHub Actions as the source.

- `check (3.12)`
- `check (3.13)`
- `check (3.14)`
- `check (3.15)`
- `portable (macos-latest)`
- `portable (windows-latest)`
- `audit`

The names must match exactly. When a job, Python version, or operating system
changes in the workflow, update the ruleset and this list too. A required check
that never runs blocks every pull request. The `coverage-badge` and
`distributions` jobs run only for `main` and version tags, so do not require them.

## Inspect the settings

With the [GitHub CLI](https://cli.github.com/), list the rules in effect on a
branch.

```sh
gh api repos/rmkane/pycalc/rules/branches/develop
gh api repos/rmkane/pycalc/rules/branches/main
```
