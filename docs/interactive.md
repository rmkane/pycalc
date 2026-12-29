# Interactive prompt

Use the prompt to work through several calculations and reuse the last answer.

## Start a session

Run `uv run pycalc -i` or `make run`. Running `uv run pycalc` alone in a
terminal prints usage guidance and exits with status 2.

```text
pycalc> 10 / 0
Error: division by zero
pycalc> 10 / 2
5.0
pycalc> ans * 3
15.0
pycalc> exit
```

After an error, correct the expression and continue.

| Input | Action |
| --- | --- |
| `help` | Show operators, constants, functions, and examples |
| Up or Down | Recall earlier input when Python provides `readline` |
| Ctrl+C | Cancel the current input |
| `exit`, `quit`, or Ctrl+D at an empty prompt | End the session |

## Reuse the last answer

`ans` holds the most recent successful result, for example `sqrt(ans)`. Errors
and inspection commands leave it unchanged. Each session starts without one.

## Keep input history

When both streams are terminals and Python provides `readline`, pycalc saves
up to 500 history entries in `~/.pycalc_history`. Set `PYCALC_HISTORY` to a
different file or run `PYCALC_HISTORY= uv run pycalc -i` to disable persistence.
Line editing and recall within the session still work without persistence.
Redirected sessions do not load or save history.

## Inspect expressions

To inspect each expression instead of evaluating it, start the prompt with
`--ast` or `--tokens`. See [Syntax trees and tokens](syntax-trees.md).
