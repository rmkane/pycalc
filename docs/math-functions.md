# Constants and functions

Use lowercase names and explicit multiplication. For a circle with radius
3, enter `pi * 3^2` for the area or `tau * 3` for the circumference.

| Constant | Meaning |
| --- | --- |
| `pi` | Ratio of circumference to diameter |
| `tau` | One full turn in radians, equal to `2 * pi` |
| `e` | Base of the natural logarithm |

Scientific notation takes precedence within numbers. `1e3` means `1000`,
whereas `1 * e` multiplies by Euler's number.

Each function takes one real argument in parentheses. Calls can be nested.

| Function | Domain | Example | Result |
| --- | --- | --- | --- |
| `sqrt` | Nonnegative numbers | `sqrt(2 + 7)^2` | `9.0` |
| `sin` | Radians | `sin(pi / 2)` | `1.0` |
| `cos` | Radians | `cos(pi)` | `-1.0` |
| `log` | Positive numbers | `log(e)` | `1.0` |

`log` is the natural logarithm. To convert degrees to radians, multiply
by `pi / 180`. As with other [floating-point results](expressions.md#numeric-results),
trigonometric results can have small rounding errors.

The [Python API](python-api.md) raises `ValueError` for domain errors such as
`sqrt(-1)` and `log(0)`. Invalid calls such as `sqrt()` raise `ExpressionError`.
Use [the prompt](command-line.md#work-at-the-prompt) to reuse a result with `ans`.
