# Development and testing

## Environment setup

Use Git, Make, and [uv](https://docs.astral.sh/uv/) from the repository root.
The project supports Python 3.12 and later. The local `.python-version` selects
3.12 for development.

```sh
make install
make install-hooks  # optional
```

`make install` runs `uv sync` to install the project and development tools
into `.venv`. Use `uv run pycalc` directly, or activate the environment in
a Bash or Zsh session to put the command on your shell's path.

```sh
source .venv/bin/activate
pycalc '2^8'
deactivate
```

The optional hook installer sets this repository's `core.hooksPath` to
`.githooks`. It refuses to replace another configured hooks directory or
an existing executable hook.

## Check a change

Run `make` to list targets. Use `make check` before committing. The pre-commit
hook and GitHub Actions run the same target. It checks the lockfile before
syncing and sets `UV_LOCKED=true` for its prerequisites. If the lockfile is
stale after an intentional dependency edit, run `uv lock` and review the diff.

| Command | Purpose |
| --- | --- |
| `make lock-check` | Verify the committed dependency resolution without changes |
| `make format` | Rewrite Python files with Ruff |
| `make format-check` | Check formatting without rewriting files |
| `make typecheck` | Run mypy in strict mode |
| `make lint` | Run Ruff checks |
| `make test` | Run the pytest suite |
| `make coverage` | Run pytest with branch coverage and generate an HTML report |

For a focused change, start with the corresponding test module.

```sh
uv run pytest tests/test_parser.py
uv run pytest tests/test_cli.py tests/test_repl.py
make check
```

For example, when changing precedence, assert the tree shape in
`tests/test_parser.py` and the numerical result in `tests/test_calculator.py`.

Add new syntax, operators, and functions to the table in `tests/test_examples.py`.
Each row gives an expression, its syntax tree, and its exact printed answer.
A test fails if an operator, constant, or function has no row. Result tables in
the [expression](expressions.md) and [function](math-functions.md) articles are
tested too, as are commands shown with a `$` prompt.

When changing an AST format, update its complete expected output in
`tests/test_formatters.py`.

See [Architecture](architecture.md) for how the stages fit together.

## Dependencies and packaging

Keep project settings in `pyproject.toml`. Use `uv add` for runtime dependencies
and `uv add --dev` for development tools. Commit the updated `uv.lock` with
dependency changes. Keep `.venv`, caches, and built distributions out of Git.

Use `make upgrade` when you want to refresh all locked dependencies within
their declared constraints. It runs `uv lock --upgrade` and syncs the local
environment. Review `git diff -- uv.lock` and run `make check` before committing.

Run `make build` to verify the lockfile and build a source archive and wheel
in `dist/`. GitHub Actions runs the checks and build on Python 3.12 through
3.15. Each job installs the wheel in an isolated environment outside the
checkout and verifies that `pycalc '2^3'` prints `8`.

Use `make clean` to delete untracked build outputs and tool caches.
It preserves `.venv`.

## Coverage

Aim for 100% statement and branch coverage. `make check` includes `make coverage`.
Both fail if combined coverage falls below 95%. The terminal report lists missed lines
and branches in `src/pycalc`. Open `htmlcov/index.html` to inspect each module.
Use `make test` for a quicker run without coverage instrumentation.

The README badge shows the lowest combined coverage across the Python
matrix. After all checks pass on a push to `main`, CI publishes the percentage
to `coverage.json` on the dedicated `coverage-badge` branch. Shields.io reads
that public file. Failed builds and pull requests leave the badge unchanged.

## Versioning

The project version lives in `pyproject.toml`. Run `make version` to display
the installed version shared by the CLI and REPL. Use `uv version --short` to
read the project version directly.

Record user-facing changes under Unreleased in the [changelog](../CHANGELOG.md).
When preparing a release, choose a patch bump for fixes, a minor bump for
compatible features, or a major bump for breaking changes.

```sh
uv version --bump patch --dry-run
```

Review the proposed version, then omit `--dry-run` to apply it. Replace
`patch` with `minor` or `major` as appropriate. Move the unreleased entries
under a dated version heading and leave an empty Unreleased section above it.
Run `make check` and `make build`, then include the updated `pyproject.toml`,
`uv.lock`, and changelog in the release commit.

## Standalone installation

Run `make install-cli` to install an editable copy with `uv tool install`.
The tool uses a separate environment and continues to reference this checkout.
Use `uv tool update-shell` if the tool directory is missing from your PATH.
Run `make uninstall-cli` to remove the tool.

## Additional checks

- `make docs-check` runs the documentation tests for local links, section
  anchors, the README index, and Python examples. These run in `make check` too.
- `make audit` queries the dependency advisory service using `uv audit --locked`.
  It needs network access and runs separately from the local pre-commit hook.
- `make dist-check` builds the distributions, checks the package metadata and
  typing markers, and exercises the wheel outside the source tree.

Hypothesis checks division identities and generates malformed input. Subprocess
tests exercise the CLI with real pipes. CI runs the full checks on Linux and
the Python suite without POSIX hook tests on macOS and Windows. Dependabot
checks uv dependencies and GitHub Actions weekly.

Pushing a matching version tag such as `v0.1.0` runs the distribution job after
the tests and audit pass. Download the wheel and source archive from the Actions
run. Publishing to a package registry remains a separate step.
