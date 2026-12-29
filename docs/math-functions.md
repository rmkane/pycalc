# Constants and functions

Use lowercase names and explicit multiplication. For a circle with radius
3, enter `pi * 3^2` for the area or `tau * 3` for the circumference.

| Constant | Meaning |
| --- | --- |
| `pi` | Ratio of circumference to diameter |
| `tau` | One full turn in radians, equal to `2 * pi` |
| `e` | Base of the natural logarithm |

The symbols `π` and `τ` also work, so `2 * π` equals `2 * pi`. Syntax trees
show the names `pi` and `tau`.

Scientific notation takes precedence within numbers. `1e3` means `1000`,
whereas `1 * e` multiplies by Euler's number.

Each function takes one real argument in parentheses. Calls can be nested.

| Function | Domain | Example | Result |
| --- | --- | --- | --- |
| `abs` | All real numbers | `abs(-3)` | `3` |
| `sqrt` | Nonnegative numbers | `sqrt(2 + 7)^2` | `9.0` |
| `cbrt` | All real numbers | `cbrt(-8)` | `-2.0` |
| `exp` | All real numbers | `exp(0)` | `1.0` |
| `log` | Positive numbers | `log(e)` | `1.0` |
| `log10` | Positive numbers | `log10(1000)` | `3.0` |
| `sin` | Radians | `sin(pi / 2)` | `1.0` |
| `cos` | Radians | `cos(pi)` | `-1.0` |
| `tan` | Radians | `tan(0)` | `0.0` |
| `asin` | From -1 to 1 | `asin(0)` | `0.0` |
| `acos` | From -1 to 1 | `acos(1)` | `0.0` |
| `atan` | All real numbers | `atan(0)` | `0.0` |

`log` is the natural logarithm and `log10` uses base 10. The inverse functions
`asin`, `acos`, and `atan` return radians. To convert degrees to radians, multiply
by `pi / 180`. As with other [floating-point results](expressions.md#numeric-results),
trigonometric results can have small rounding errors.

The [Python API](python-api.md) raises `ValueError` for domain errors such as
`sqrt(-1)` and `log(0)`, and `OverflowError` for results too large for a float,
such as `exp(1000)`. Invalid calls such as `sqrt()` raise `ExpressionError`.
Use [the prompt](command-line.md#work-at-the-prompt) to reuse a result with `ans`.
