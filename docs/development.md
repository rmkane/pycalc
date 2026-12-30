# Development setup

Set up a checkout, then check your changes before opening a
[pull request](pull-requests.md).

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

See [Testing](testing.md) for running part of the suite and adding tests, and
[Architecture](architecture.md) for how the code fits together.

## Browse the code reference

Run `make docs` to generate searchable HTML pages from the docstrings and type
hints, then open `site/index.html`. The target downloads
[pdoc](https://pdoc.dev) when needed without adding it to the project. Git
ignores the generated pages, so run it again after changing the code.

## Manage dependencies

Keep project settings in `pyproject.toml`. Use `uv add` for runtime dependencies
and `uv add --dev` for development tools. Commit the updated `uv.lock` with
dependency changes. Keep `.venv`, caches, and built distributions out of Git.

Use `make upgrade` when you want to refresh all locked dependencies within
their declared constraints. It runs `uv lock --upgrade` and syncs the local
environment. Review `git diff -- uv.lock` and run `make check` before committing.

## Build and audit

| Command | Purpose |
| --- | --- |
| `make build` | Build a source archive and wheel in `dist/` |
| `make dist-check` | Build, then check the metadata and run the installed wheel |
| `make audit` | Check dependencies for known vulnerabilities (needs network access) |
| `make clean` | Delete build outputs and tool caches, but keep `.venv` |

CI runs the build and audit too. See [Releasing](releasing.md) for how packages
are published.

## Install your checkout as a command

Run `make install-cli` to install an editable copy with `uv tool install`.
The tool uses a separate environment and continues to reference this checkout.
Use `uv tool update-shell` if the tool directory is missing from your PATH.
Run `make uninstall-cli` to remove the tool.
