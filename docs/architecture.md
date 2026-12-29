# Architecture

The console command and `python -m pycalc` both call `cli.main`. It uses
`argparse` to select a mode. An expression on the command line runs once.
Without an expression, a terminal starts the REPL and redirected input is
read as one expression. Use `-i` or `--interactive` without an expression to
force a session.

`repl.py` handles prompts, blank lines, `help`, `exit`, and `quit`. Ctrl+C
cancels the current input and Ctrl+D exits. Where available, `readline`
enables arrow-key history for the session. Both modes use
`cli.run_expression`. Errors go to standard error and return status 1 in
one-shot mode. In a session, the prompt returns after an error.

Python callers can use `from pycalc import calculate`. The function in
`__init__.py` connects three stages.

1. `tokenizer.py` splits text into numbers, operators, and parentheses.
2. `parser.py` uses recursive descent to build the immutable syntax tree
   defined in `ast.py`. Powers associate to the right and bind more tightly
   than a leading sign, so `-2^2` evaluates to `-4`.
3. `evaluator.py` walks the tree and applies Python arithmetic operators.
   Both `^` and `**` mean exponentiation.

`operators.py` defines the operator types, precedence groups, and read-only
function mappings shared by the tokenizer, parser, and evaluator.

Run `make check` for formatting, type checks, lint, and tests. CI and the
optional pre-commit hook run the same target.
