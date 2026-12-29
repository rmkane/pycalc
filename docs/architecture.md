# Architecture

`pycalc` is a Python package in `src/pycalc`. Its `main` function provides the
`pycalc` command declared in `pyproject.toml`.

Tests live in `tests/`. The Makefile provides development commands using `uv`,
and the optional Git pre-commit hook runs formatting, type, lint, and test
checks.
