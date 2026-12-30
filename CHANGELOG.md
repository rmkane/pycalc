# Changelog

## Unreleased

## 0.3.0 - 2026-12-29

### Added

- Complete function, constant, variable, and command names with Tab at the
  interactive prompt.
- Suggest a similar name when a function, constant, or variable is misspelled.

## 0.2.0 - 2026-12-29

### Added

- Store values at the interactive prompt with `r = 5`. List variables with
  `vars` and clear them with `reset`.

### Changed

- Report an unknown function separately from an unknown name.

## 0.1.0 - 2026-12-29

### Added

- Evaluate arithmetic expressions with the `pycalc` command, piped input,
  or the Python `calculate()` API.
- Start an interactive session with `pycalc -i` or `make run`. Running
  `pycalc` alone in a terminal now prints usage guidance.
- Check the installed version with `pycalc --version` or `pycalc -V`.
  The interactive prompt displays the same version at startup.
- Generate terminal and HTML branch coverage reports with `make coverage`.
- Locate syntax errors by line and column, with a caret in the CLI and REPL.
- Mix matching parentheses, square brackets, and braces in expressions.
- Use `//` for floor division and `%` for modulo with real operands.
- Inspect the expression tree without evaluating it using `--ast` or `parse_source`.
- Export ASTs as JSON, YAML, XML, Graphviz DOT, Mermaid, or S-expressions.
- Save results or ASTs with `-o FILE` and use `-` for standard input or output.
- Include a `py.typed` marker for Python type checkers.
- Evaluate `pi`, `e`, `tau`, `sqrt`, `sin`, `cos`, and `log`.
- Evaluate `abs`, `cbrt`, `exp`, `log10`, `tan`, `asin`, `acos`, and `atan`.
- Evaluate `floor`, `ceil`, `degrees`, and `radians`, plus `min`, `max`, `hypot`,
  and `atan2` with two arguments.
- Accept `π` and `τ` as symbols for `pi` and `tau`.
- Reuse the previous result in the REPL with `ans`.
- Recall REPL input across terminal sessions. Set `PYCALC_HISTORY` to move
  or disable the history file.
- Inspect tokens as a JSON array with `--tokens`.
- Evaluate each line of standard input with `--lines`, with optional
  JSON Lines output.

### Changed

- Hold function arguments in `CallNode.arguments`. JSON, YAML, and XML ASTs
  list them under `arguments` instead of `argument`.
- Reject fractional powers of negative numbers instead of returning complex
  results. `Number` is now `int | float`.
- Accept only the digits `0` through `9` in numbers.
- Limit expression length and integer size and reject non-finite calculations.
- Replace regular output files atomically and reject symlink destinations.
- Exit quietly on closed pipes and return 130 on one-shot interrupts.

### Fixed

- Evaluate long operator chains without reporting them as deeply nested.
- Report oversized results and deep nesting with the same readable messages
  in one-shot, interactive, and batch modes.
- Return status 1 without a shutdown error when a Windows stdout pipe closes.
