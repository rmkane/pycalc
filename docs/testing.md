# Testing

Every behavior change needs a test. The suite runs in seconds, so run it often.

## Run the tests

For a focused change, start with the corresponding test module.

```sh
uv run pytest tests/test_parser.py
uv run pytest tests/test_cli.py tests/test_repl.py
make check
```

Use `make test` for the whole suite, or `make check` to add formatting, types,
lint, and coverage.

## Choose where to add a test

| Change | Test file |
| --- | --- |
| Syntax, operators, or functions | `tests/test_examples.py` |
| Operator precedence | `tests/test_parser.py` and `tests/test_calculator.py` |
| An AST output format | `tests/test_formatters.py` |
| Command-line options | `tests/test_cli.py` |
| The interactive prompt | `tests/test_repl.py` |
| Tab completion | `tests/test_completion.py` |
| Batch mode | `tests/test_batch.py` |

Each row in `tests/test_examples.py` gives an expression, its syntax tree, and
its exact printed answer. A test fails if an operator, constant, or function has
no row. `tests/test_formatters.py` holds the complete expected output of every
AST format.

## Documentation tests

`make docs-check` tests the documentation, and `make check` includes it.

- Local links and section anchors must resolve.
- The README must link to every article.
- Python examples in articles and in the public API's docstrings must run.
- Commands shown with a `$` prompt must print the output below them.
- Result tables for [expressions](expressions.md) and
  [functions](math-functions.md) must match real answers.

## Coverage

Aim for 100% statement and branch coverage. `make check` includes `make coverage`.
Both fail if combined coverage falls below 95%. The terminal report lists
missed lines and branches in `src/pycalc`. Open `htmlcov/index.html` to inspect
each module. Use `make test` for a quicker run without coverage instrumentation.

The README badge shows the lowest combined coverage across the Python
matrix. After all checks pass on a push to `main`, CI publishes the percentage
to `coverage.json` on the dedicated `coverage-badge` branch. Shields.io reads
that public file. Failed builds and pull requests leave the badge unchanged.

## What CI adds

CI runs the full checks on Linux with Python 3.12 through 3.15. It runs the
Python suite on macOS and Windows without the POSIX hook tests. Subprocess tests
exercise the CLI with real pipes, and Hypothesis generates division cases and
malformed input.
