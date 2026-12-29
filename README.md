# pycalc

[![CI][ci]][ci-workflow]
[![Coverage][coverage-badge]][ci-workflow]
[![Python 3.12+][python-badge]](pyproject.toml)
[![License: GPL v3 only][license-badge]](LICENSE)

Evaluate arithmetic expressions in your terminal, in an interactive session,
or from Python. Requires Python 3.12 or later and uses only the standard
library at runtime. Licensed under the [GNU GPL version 3 only](LICENSE).

## Getting started

With [uv](https://docs.astral.sh/uv/) installed, add the `pycalc` command.

```sh
uv tool install git+https://github.com/rmkane/pycalc@v0.1.0
pycalc '(2 + 3) * 4'  # prints 20
```

To work from a checkout instead, install Make and run these commands from the
repository root.

```sh
make install
uv run pycalc '(2 + 3) * 4'  # prints 20
uv run pycalc -i             # opens the interactive prompt, like make run
```

At the prompt, enter an expression, type `help` for examples, or `exit` to quit.

## Documentation

- [Command line and interactive sessions](docs/command-line.md)
- [Expression syntax and precedence](docs/expressions.md)
- [Constants and functions](docs/math-functions.md)
- [Python API](docs/python-api.md)
- [Development and testing](docs/development.md)
- [Releasing](docs/releasing.md)
- [Repository settings](docs/repository-settings.md)
- [Architecture](docs/architecture.md)
- [Changelog](CHANGELOG.md)

<!-- References -->

  [ci]: https://github.com/rmkane/pycalc/actions/workflows/ci.yml/badge.svg?branch=main
  [ci-workflow]: https://github.com/rmkane/pycalc/actions/workflows/ci.yml
  [coverage-badge]: https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Frmkane%2Fpycalc%2Fcoverage-badge%2Fcoverage.json
  [python-badge]: https://img.shields.io/badge/python-3.12%2B-3776AB
  [license-badge]: https://img.shields.io/badge/license-GPLv3%20only-blue
