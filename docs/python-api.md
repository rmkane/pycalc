# Python API

Use `calculate(source: str) -> Number` to evaluate a single expression.
The function returns a value without printing or reading from the terminal.
The public type alias `Number` represents `int | float`.

## Install the library

Add pycalc to a uv project.

```sh
uv add git+https://github.com/rmkane/pycalc@v0.3.0
```

To try it from a checkout instead, start Python with `uv run python`.

## Calculate a result

```pycon
>>> from pycalc import calculate
>>> calculate("2 * (3 + 4)")
14
>>> calculate("2^-3")
0.125
>>> calculate("1.5e2 / 3")
50.0
```

## Handle errors

Callers decide how to report failures. Catch the exceptions relevant to
your application.

```pycon
>>> try:
...     calculate("10 / 0")
... except ZeroDivisionError:
...     print("Choose a nonzero divisor.")
Choose a nonzero divisor.
```

| Exception | Example cause |
| --- | --- |
| `ExpressionError` | Empty input, an unexpected token, or mismatched brackets |
| `ValueError` | Invalid function domains or fractional powers of negative numbers |
| `ArithmeticError` | Division by zero or floating-point overflow during a power |
| `RecursionError` | Deeply nested input, or formatting a very deep tree |

Import `ExpressionError` from `pycalc` to handle syntax errors. It subclasses
`ValueError` and exposes one-based `line` and `column` attributes plus the
offending line as `text`. A missing operand points just past the last token.

## Resource limits

`parse_source` and `calculate` accept up to 65,536 characters. Longer input
raises `ValueError`. Evaluation rejects integers larger than 65,536 bits and
non-finite numbers with `OverflowError`. The evaluator checks the minimum
size of integer powers before computing them. Python also limits recursion
and decimal conversion, so a valid integer may still be too long to print.
Long operator chains evaluate without recursion, but formatting their syntax
trees can still reach the recursion limit.
These limits do not provide process isolation or execution deadlines.

See [Expression syntax](expressions.md) for the supported grammar and
[Architecture](architecture.md) for the stages behind `calculate`.

## Inspect an expression

Use `parse_source` to get the root node without evaluating the expression.
The [CLI tree view](syntax-trees.md#inspect-the-syntax-tree) uses the same
formatter.

```pycon
>>> from pycalc import parse_source
>>> from pycalc.ast import format_tree
>>> print(format_tree(parse_source("1 / 0")))
BinaryNode("/")
├── LiteralNode(1)
└── LiteralNode(0)
```

Use `format_ast` to select any [output format](syntax-trees.md#choose-an-output-format).
It returns a string and defaults to `tree`.

```pycon
>>> from pycalc.formatters import format_ast
>>> format_ast(parse_source("2 + 3 * 4"), "sexpr")
'(+ 2 (* 3 4))'
```
