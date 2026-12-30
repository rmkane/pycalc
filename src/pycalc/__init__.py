"""Evaluate arithmetic expressions and inspect their syntax trees.

Use `calculate` for an answer and `parse_source` for a syntax tree.

>>> from pycalc import calculate, parse_source
>>> calculate("2 * (3 + 4)")
14
>>> parse_source("2 + 3")
BinaryNode(op='+', left=LiteralNode(value=2), right=LiteralNode(value=3))

Syntax errors raise `ExpressionError`, which records where the problem is.

>>> from pycalc import ExpressionError
>>> try:
...     calculate("2 + * 3")
... except ExpressionError as error:
...     print(error.line, error.column)
1 5

## Modules

An expression passes through these modules in order.

- `pycalc.tokenizer` splits the source into tokens.
- `pycalc.parser` builds a tree of `pycalc.ast` nodes.
- `pycalc.evaluator` calculates the value of the tree.
- `pycalc.calculator` connects these steps.

These modules define the language.

- `pycalc.operators` holds precedence groups and arithmetic.
- `pycalc.functions` holds constants and functions.
- `pycalc.limits` holds size limits.
- `pycalc.errors` holds syntax errors and user messages.
- `pycalc.suggestions` finds the closest match for a misspelled name.

These modules provide the command line.

- `pycalc.cli` reads options and runs one calculation.
- `pycalc.repl` runs the interactive prompt.
- `pycalc.completion` completes names with Tab.
- `pycalc.history` saves the prompt's input history.
- `pycalc.terminal` loads line editing for both.
- `pycalc.batch` evaluates many lines.
- `pycalc.formatters` renders syntax trees.
- `pycalc.output` writes results.
- `pycalc.exit_codes` defines exit statuses.
- `pycalc.version` reads the installed version.
"""

from .calculator import calculate, parse_source
from .errors import ExpressionError
from .operators import Number

__all__ = ["ExpressionError", "Number", "calculate", "parse_source"]
