# Command line and interactive sessions

## Evaluate one expression

Run commands from the project root. Quote the expression so the shell passes
brackets and multiplication signs through to pycalc.
If Zsh reports `no matches found: 3*2`, use `uv run pycalc '3*2'`.
Without quotes, the shell treats `*` as a filename wildcard.

```sh
uv run pycalc '2 * (3 + 4)'   # 14
uv run pycalc '-2^2'          # -4
make calc EXPR='(2 + 3) * 4'  # 20
```

Run `uv run pycalc --version` or `uv run pycalc -V` to print the installed
version and exit. The interactive session shows the same version at startup.

Use `uv run pycalc --help` to list options. The equivalent module entry point
is `uv run python -m pycalc`. To use the shorter `pycalc` command, see
[Environment setup](development.md#environment-setup).

## Work at the prompt

Run `uv run pycalc -i` or `make run`. Running `uv run pycalc` alone in a
terminal prints usage guidance and exits with status 2. Use `ans` to recall
the most recent successful numeric result, for example `sqrt(ans)`. Errors
and inspection commands leave that result unchanged. Each session starts fresh.
After a calculation error, you can correct the expression and continue.

```text
pycalc> 10 / 0
Error: division by zero
pycalc> 10 / 2
5.0
pycalc> exit
```

| Input | Action |
| --- | --- |
| `help` | Show operators, functions, and an example |
| Up or Down | Recall session history when Python provides `readline` |
| Ctrl+C | Cancel the current input |
| `exit`, `quit`, or Ctrl+D at an empty prompt | End the session |

When both streams are terminals and Python provides `readline`, pycalc saves
up to 500 history entries in `~/.pycalc_history`. Set `PYCALC_HISTORY` to a
different file or run `PYCALC_HISTORY= uv run pycalc -i` to disable persistence.
Line editing and recall within the session still work without persistence.
Redirected sessions do not load or save history.

## Pipe input

With no arguments and redirected input, pycalc reads **one expression**
through the end of the stream. A newline acts like a space.

```sh
printf '2 +\n3\n' | uv run pycalc  # 5
```

For independent calculations without prompts, use [batch mode](#batch-mode).
Use `-i` for a session with a welcome banner, prompts, and shared `ans`.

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

See [Expression syntax](expressions.md) for supported input and common mistakes.

## Read a syntax error

For example, `uv run pycalc '2 + * 3'` writes this diagnostic to standard error.

```text
Error: expected a number or opening bracket, got '*' at line 1, column 5
2 + * 3
    ^
```

The caret marks where parsing failed. Supply the missing operand or remove
the extra operator. For multiline input, the diagnostic shows just the
affected line. Line and column numbers start at one.

## Inspect the syntax tree

Pass `--ast` to see how pycalc groups an expression before evaluation.

```text
$ uv run pycalc --ast '2 + 3 * 4'
BinaryNode("+")
├── LiteralNode(2)
└── BinaryNode("*")
    ├── LiteralNode(3)
    └── LiteralNode(4)
```

The two children of a binary operator are its left and right operands.
Brackets affect the tree shape without adding nodes. Syntax errors still
produce diagnostics, but `1 / 0` prints a tree because no arithmetic runs.

Pipe an expression to `uv run pycalc --ast` or use `uv run pycalc -i --ast`
to inspect each expression at the prompt. See [Architecture](architecture.md)
for how the evaluator walks the tree.

### Choose an output format

Use `--ast --format NAME` or `--ast -f NAME`. These formats require `--ast`.
For scripts, use one-shot mode so prompts and the welcome banner stay out
of the output.

| Format | Output |
| --- | --- |
| `tree` | Indented Unicode tree (default) |
| `json` | Nested JSON object |
| `yaml` | YAML block mapping |
| `xml` | XML document with an `<ast>` root |
| `dot` | Graphviz directed graph |
| `mermaid` | Top-down flowchart for a Mermaid code block |
| `sexpr` | Prefix S-expression, such as `(+ 2 (* 3 4))` |

```sh
uv run pycalc --ast --format json '2 + 3 * 4'
echo '1 / 0' | uv run pycalc --ast -f yaml
uv run pycalc --ast -f mermaid '2^3^4' > tree.mmd
uv run pycalc -i --ast -f sexpr
```

With Graphviz installed, pipe DOT output into its renderer to create an SVG.

```sh
uv run pycalc --ast -f dot '2 + 3 * 4' | dot -Tsvg > tree.svg
```

JSON, YAML, and XML share the same fields. A literal has `type` and `value`.
A unary node has `type`, `operator`, and `operand`. A binary node has `type`,
`operator`, `left`, and `right`. JSON and YAML reject non-finite numbers.
Both diagram formats label edges with the operand role.

A named constant appears as a `name` node. A function call has type `call`
and fields `name` and `arguments`, which is a list. XML wraps each item in an
`<argument>` element.

## Inspect tokens

`--tokens` prints the tokenizer's output as a JSON array without parsing
or evaluating it. It preserves unknown characters for debugging.

```text
$ uv run pycalc --tokens 'sin(pi/2)'
["sin", "(", "pi", "/", "2", ")"]
```

## Batch mode

`--lines` reads independent expressions from stdin. It skips blank lines,
prints each successful result immediately, reports errors to stderr, and
continues. The exit status is 1 if any calculation failed. Each line has
its own input limit. Batch mode cannot use `ans`, `-i`, `--tokens`, or `--ast`.

```sh
printf 'sqrt(9)\nsin(pi/2)\n' | uv run pycalc --lines
printf '3+4\n1/0\n' | uv run pycalc --lines -f jsonl
```

JSON Lines includes a record for each nonblank input line, with the original
line number.

```jsonl
{"line": 1, "result": 7}
{"line": 2, "error": "division by zero"}
```

With `-o FILE`, a failed plain batch preserves the original file. JSON Lines
writes the complete report, including error records, even on status 1.
