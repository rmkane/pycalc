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

Put arguments in parentheses and separate two arguments with a comma. Calls
can be nested, as in `max(1, max(5, 3))`.

| Function | Domain | Example | Result |
| --- | --- | --- | --- |
| `abs` | All real numbers | `abs(-3)` | `3` |
| `floor` | All real numbers | `floor(-2.5)` | `-3` |
| `ceil` | All real numbers | `ceil(-2.5)` | `-2` |
| `min` | Two real numbers | `min(2, -3)` | `-3` |
| `max` | Two real numbers | `max(2, -3)` | `2` |
| `sqrt` | Nonnegative numbers | `sqrt(2 + 7)^2` | `9.0` |
| `cbrt` | All real numbers | `cbrt(-8)` | `-2.0` |
| `hypot` | Two real numbers | `hypot(3, 4)` | `5.0` |
| `exp` | All real numbers | `exp(0)` | `1.0` |
| `log` | Positive numbers | `log(e)` | `1.0` |
| `log10` | Positive numbers | `log10(1000)` | `3.0` |
| `sin` | Radians | `sin(pi / 2)` | `1.0` |
| `cos` | Radians | `cos(pi)` | `-1.0` |
| `tan` | Radians | `tan(0)` | `0.0` |
| `asin` | From -1 to 1 | `asin(0)` | `0.0` |
| `acos` | From -1 to 1 | `acos(1)` | `0.0` |
| `atan` | All real numbers | `atan(0)` | `0.0` |
| `atan2` | Two real numbers | `atan2(0, 1)` | `0.0` |
| `degrees` | Radians | `degrees(pi)` | `180.0` |
| `radians` | Degrees | `radians(0)` | `0.0` |

`log` is the natural logarithm and `log10` uses base 10. `hypot(x, y)`
is the length of the hypotenuse of a right triangle with legs `x` and `y`.

The inverse functions `asin`, `acos`, `atan`, and `atan2` return radians.
`atan2(y, x)` takes `y` first and gives the angle of the point `(x, y)` in the
correct quadrant. For an angle in degrees, use `sin(radians(30))`. As with other
[floating-point results](expressions.md#numeric-results), trigonometric results can have small rounding errors.

The [Python API](python-api.md) raises `ValueError` for domain errors such as
`sqrt(-1)` and `log(0)`, and `OverflowError` for results too large for a float,
such as `exp(1000)`. Invalid calls such as `sqrt()` raise `ExpressionError`.
Use [the prompt](interactive.md#reuse-the-last-answer) to reuse a result with `ans`.
