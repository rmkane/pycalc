# Interactive prompt

Use the prompt to work through several calculations, reuse the last answer, and
store values in variables.

## Start a session

Run `uv run pycalc -i`, `uv run pycalc --interactive`, or `make run`. Running `uv run pycalc` alone in a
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
| `vars` | List variables and their values |
| `reset` | Clear all variables and `ans` |
| Tab | Complete a name, as in `sq` to `sqrt(` |
| Up or Down | Recall earlier input when Python provides `readline` |
| Ctrl+C | Cancel the current input |
| `exit`, `quit`, or Ctrl+D at an empty prompt | End the session |

## Reuse the last answer

`ans` holds the most recent successful result, for example `sqrt(ans)`. Errors
and inspection commands leave it unchanged. Each session starts without one.

## Store values in variables

Assign a result to a name, then use the name in later expressions.

```text
pycalc> r = 5
5
pycalc> area = π * r^2
78.53981633974483
pycalc> area / 2
39.269908169872416
```

- Names use letters, digits, and underscores, and cannot start with a digit.
  Uppercase and lowercase letters are different.
- Built-in names such as `pi`, `sin`, `ans`, and `vars` cannot be assigned.
- Using a name before assigning it reports an `unassigned variable` error.
  It also [suggests a similar name](command-line.md#read-a-syntax-error), if any.
- A variable keeps the value it was given. Changing `r` does not update `area`.
- A failed assignment leaves the old value in place.
- Assigning a value also updates `ans`.

Variables last until `reset` or the end of the session. They exist only at the
prompt, not in one-shot calculations, [batch mode](batch-mode.md), or the
[Python API](python-api.md). Assignment is also unavailable with `--ast` and
`--tokens`.

## Complete names with Tab

Press Tab to finish a constant, function, or variable name. Functions include the
opening bracket. If several names match, Tab completes the part they share and
lists the choices. Commands such as `vars` complete only at the start of a line.

Completion needs a terminal and `readline`, like history. Without them, Tab has
no special effect.

## Keep input history

When both streams are terminals and Python provides `readline`, pycalc saves
up to 500 history entries in `~/.pycalc_history`. Set `PYCALC_HISTORY` to a
different file or run `PYCALC_HISTORY= uv run pycalc -i` to disable persistence.
Line editing and recall within the session still work without persistence.
Redirected sessions do not load or save history.

## Inspect expressions

To inspect each expression instead of evaluating it, start the prompt with
`--ast` or `--tokens`. See [Syntax trees and tokens](syntax-trees.md).
