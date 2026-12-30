# Architecture

The public [Python API](python-api.md) connects three functions in
[`src/pycalc/calculator.py`](../src/pycalc/calculator.py).

```python
def calculate(source: str) -> Number:
    return evaluate(parse_source(source))
```

## Trace an expression

For `2 + 3 * 4`, [the tokenizer](../src/pycalc/tokenizer.py) produces
`("2", "+", "3", "*", "4")`. It matches longer operators first so `**`
stays together. It preserves unexpected characters for the parser to reject.

[The parser](../src/pycalc/parser.py) builds this abstract syntax tree (AST).

```text
BinaryNode("+")
├── LiteralNode(2)
└── BinaryNode("*")
    ├── LiteralNode(3)
    └── LiteralNode(4)
```

[The evaluator](../src/pycalc/evaluator.py) evaluates the two children of
each binary node before applying its operator. Multiplication produces
`12`, then addition produces `14`. It walks left operands in a loop, so a long
chain such as `1 + 1 + ...` does not consume the recursion limit.
Grouping brackets change the tree shape without requiring a separate node type.

## Parsing and precedence

Each recursive descent helper takes the tokens, a position, and any session
[variables](#names-and-calls). It returns a node and the position of the next
unread token. The top-level `parse`
rejects leftover tokens so an input like `2 3` cannot silently produce `2`.

- `parse_expression` and `parse_term` use `parse_chain` to fold sums and
  products from left to right.
- `parse_unary` handles leading signs. `parse_power` parses its right operand
  through `parse_unary`, allowing signed exponents and right-associative powers.
- `parse_primary` picks the helper for the next token: `parse_number`,
  `parse_name`, `parse_call`, or `parse_group` for `()`, `[]`, or `{}`.

[`ast.py`](../src/pycalc/ast.py) defines frozen, slotted nodes.
[`operators.py`](../src/pycalc/operators.py) holds numeric and operator types,
precedence groups, and read-only mappings to Python arithmetic functions.
[`limits.py`](../src/pycalc/limits.py) sets the maximum source length and integer
size that the tokenizer and evaluator enforce.
See [Expression syntax](expressions.md) for examples of each precedence rule.

## Entry points and I/O

The `pycalc` script declared in [pyproject.toml](../pyproject.toml) and
[`python -m pycalc`](../src/pycalc/__main__.py) both call
[`cli.main`](../src/pycalc/cli.py). It parses arguments and selects a
[command-line mode](command-line.md).

One-shot evaluation calls `run_expression` directly. For interactive input,
the CLI passes that same function to [the REPL](../src/pycalc/repl.py).
It returns the result, or `None` after reporting an error. The REPL owns prompts,
commands, `ans`, and variables. It continues after a failed calculation, while a
one-shot invocation returns a failure status from
[`exit_codes.py`](../src/pycalc/exit_codes.py).

[`history.py`](../src/pycalc/history.py) wraps the session in a context manager
that enables line editing and persists terminal input. A missing `readline`
or unusable history file leaves the calculator running without persistence.
[`completion.py`](../src/pycalc/completion.py) adds Tab completion the same way.
The REPL supplies the names that are valid at the cursor. Both use
[`terminal.py`](../src/pycalc/terminal.py) to load `readline`.

In [batch mode](batch-mode.md), [`batch.py`](../src/pycalc/batch.py)
calls `calculate` for each input line. It passes a lazy stream of records to
[`output.py`](../src/pycalc/output.py), which prints each one immediately or
replaces the output file after the batch finishes.

## Syntax diagnostics

The parser raises `ParseError` with the index of the offending token.
On failure, `parse_with_names` asks the tokenizer to locate that token in the
original source. This keeps whitespace out of the syntax tree and avoids storing
offsets for successful calculations. The public [Python API](python-api.md)
raises `ExpressionError`. The CLI renders the source line and caret for both
one-shot calculations and interactive sessions.

[`errors.py`](../src/pycalc/errors.py) also supplies `describe_error`, which
gives one-shot, interactive, and batch modes the same message for deep nesting.

For an unknown name, the parser collects the names that fit: only functions for a
call, or any built-in name or variable otherwise.
[`suggestions.py`](../src/pycalc/suggestions.py) picks the closest one, if any is
similar enough, and the parser adds it to the message.

## Token output

With `--tokens`, the CLI prints the tokenizer's tuple as JSON and skips
parsing. The tokenizer enforces the source length limit for every mode.

## AST output

`parse_source` returns the same tree used by the evaluator. In AST mode,
the CLI passes that tree to `format_ast` in the `formatters` package.
Structured formats share one mapping of node fields. DOT and Mermaid share
a traversal that assigns distinct identifiers to each occurrence of a node.
See [output formats](syntax-trees.md#choose-an-output-format) for examples.

## Names and calls

The parser recognizes names and function calls as primary expressions.
`NameNode` keeps a symbolic constant or `ans`. `CallNode` holds a function name
and a tuple of arguments.

[`functions.py`](../src/pycalc/functions.py) defines the built-in
[constants and functions](math-functions.md) in read-only mappings. It records
how many arguments each function takes, and the parser rejects any other count.
To add a function, add one entry there, an example test, and a documentation row.

The REPL keeps `ans` and its [variables](interactive.md#store-values-in-variables)
in an immutable `Session`. Each line returns the session for the next one, so
library calls and batch calculations share no mutable state.

For an assignment, the REPL separates the name from the expression. It passes its
variables to `parse_with_names`, and the parser replaces each one with a
`LiteralNode`. The evaluator receives `ans` but never sees a variable.
