# pycalc

A Python command-line calculator for arithmetic expressions.

## Getting started

Install [uv](https://docs.astral.sh/uv/), Git, and Make, then run:

```sh
make install
make install-hooks  # optional: run checks before commits
make run            # start an interactive session in a terminal
make calc EXPR='(2 + 3) * 4'
uv run pycalc "2 * (3 + 4)"
echo "2^3" | uv run pycalc
```

At the prompt, type `help` for examples or `exit` to quit. Use `uv run pycalc -i`
to force interactive mode when input is redirected.

Run `make` to list commands or `make check` to check formatting, types, lint, and tests.

## Documentation

- [Architecture](docs/architecture.md)
