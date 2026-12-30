# Command line

Pass an expression to `pycalc` to print its answer. These examples run from a
checkout. With an [installed copy](../README.md#getting-started), drop `uv run`.

| To do this | Use |
| --- | --- |
| Calculate one expression | `uv run pycalc '2 + 3'` |
| Work through several calculations | [Interactive prompt](interactive.md) with `-i` |
| Evaluate each line of a file | [Batch mode](batch-mode.md) with `--lines` |
| See how an expression is parsed | [Syntax trees and tokens](syntax-trees.md) with `--ast` or `--tokens` |

## Evaluate one expression

Quote the expression so the shell passes brackets and multiplication signs
through to pycalc. Without quotes, the shell treats `*` as a filename wildcard.
If Zsh reports `no matches found: 3*2`, use `uv run pycalc '3*2'`.

```sh
uv run pycalc '2 * (3 + 4)'   # 14
uv run pycalc '-2^2'          # -4
make calc EXPR='(2 + 3) * 4'  # 20
```

Run `uv run pycalc --version` or `uv run pycalc -V` to print the installed
version and exit. The interactive session shows the same version at startup.

Use `uv run pycalc --help` to list options. The equivalent module entry point
is `uv run python -m pycalc`.

## Pipe input

With no arguments and redirected input, pycalc reads **one expression**
through the end of the stream. A newline acts like a space.

```sh
printf '2 +\n3\n' | uv run pycalc  # 5
```

For independent calculations without prompts, use [batch mode](batch-mode.md).
Use `-i` for a [session](interactive.md) with prompts and shared `ans`.

```sh
printf '2 + 3\n4 * 5\n' | uv run pycalc -i
```

## Write results to a file

Use `-o FILE` or `--output FILE` to save a calculation or an AST. Omit the
option or use `-o -` to write to standard output. A lone `-` in place of
the expression reads standard input, even in a terminal. Press Ctrl+D on
an empty line to finish terminal input.

```sh
uv run pycalc '2 + 3' -o result.txt
uv run pycalc --ast -f json '2 + 3' --output ast.json
echo '2 + 3' | uv run pycalc --ast -f xml - -o ast.xml
echo '2 + 3' | uv run pycalc - -o -
```

File output uses UTF-8 with a final newline. A successful calculation or
render replaces the file contents. A syntax, calculation, or formatting
error leaves the file untouched. The CLI writes a temporary file in the same
directory and replaces the destination only after closing it successfully.
Use a regular file in an existing directory. Symlinks and special files are
rejected. Interactive sessions reject file destinations.

## Use pycalc in a script

For machine-readable output, use one-shot mode. A successful calculation
writes the result to standard output by default. Errors go to standard error.

| Exit status | Meaning |
| --- | --- |
| 0 | Success, help displayed, or a session closed normally |
| 1 | Calculation, formatting, or output failed |
| 2 | Invalid CLI arguments, such as combining `-i` with an expression |
| 130 | Ctrl+C interrupted a one-shot invocation |

A closed downstream pipe exits with status 1 without a traceback. Input is
limited to 65,536 characters per expression, including whitespace. See
[Resource limits](python-api.md#resource-limits) for numeric limits.

## Read a syntax error

For example, `uv run pycalc '2 + * 3'` writes this diagnostic to standard error.

```text
Error: expected a number or opening bracket, got '*' at line 1, column 5
2 + * 3
    ^
```

The caret marks where parsing failed. Supply the missing operand or remove
the extra operator. For multiline input, the diagnostic shows just the
affected line. Line and column numbers start at one. See
[Common mistakes](expressions.md#common-mistakes) for frequent causes.

If a misspelled name is close to a known one, the message suggests it.

```text
Error: unknown function 'sqr' (did you mean 'sqrt'?) at line 1, column 1
sqr(2)
^
```
