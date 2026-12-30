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

```text
pycalc> r = 5
5
pycalc> π * r^2
78.53981633974483
```

## Documentation

### Use pycalc

- [Command line](docs/command-line.md): evaluate, pipe, and save results
- [Interactive prompt](docs/interactive.md): reuse answers and store variables
- [Batch mode](docs/batch-mode.md): evaluate many lines at once
- [Expression syntax](docs/expressions.md): operators, precedence, and mistakes
- [Constants and functions](docs/math-functions.md): `pi`, `sqrt`, `hypot`, and more
- [Syntax trees and tokens](docs/syntax-trees.md): see how input is parsed
- [Python API](docs/python-api.md): calculate from your own code

### Contribute

- [Development setup](docs/development.md): install, check, and browse the code
- [Testing](docs/testing.md): run tests and choose where to add them
- [Pull requests](docs/pull-requests.md): branch, rebase, and merge
- [Architecture](docs/architecture.md): how an expression becomes an answer

### Maintain

- [Releasing](docs/releasing.md): prepare, tag, and publish a version
- [Repository settings](docs/repository-settings.md): branch rules and CI checks
- [Changelog](CHANGELOG.md): what changed in each version

<!-- References -->

  [ci]: https://github.com/rmkane/pycalc/actions/workflows/ci.yml/badge.svg?branch=main
  [ci-workflow]: https://github.com/rmkane/pycalc/actions/workflows/ci.yml
  [coverage-badge]: https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Frmkane%2Fpycalc%2Fcoverage-badge%2Fcoverage.json
  [python-badge]: https://img.shields.io/badge/python-3.12%2B-3776AB
  [license-badge]: https://img.shields.io/badge/license-GPLv3%20only-blue
