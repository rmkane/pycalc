# Expression syntax and precedence

Use integers (`42`), decimals (`.5`, `2.`), or scientific notation (`1.5e-3`)
with the digits `0` through `9`.
Whitespace between tokens is optional. Parentheses `()`, square brackets `[]`,
and braces `{}` all group expressions the same way. You can nest them in any
order as long as each closing bracket matches the innermost open bracket.
Write multiplication explicitly, as in `2 * [3 + 4]`. Expressions can also use
[constants and functions](math-functions.md) such as `pi` and `sqrt(9)`.

## How expressions group

| Expression | Grouping | Result |
| --- | --- | --- |
| `2 + 3 * 4` | `2 + (3 * 4)` | `14` |
| `([4+2]-8)*9` | `((4+2)-8)*9` | `-18` |
| `8 // 3 * 2` | `(8 // 3) * 2` | `4` |
| `8 / 4 / 2` | `(8 / 4) / 2` | `1.0` |
| `5 - 3 - 1` | `(5 - 3) - 1` | `1` |
| `2^3**2` | `2^(3**2)` | `512` |
| `-2^2` | `-(2^2)` | `-4` |
| `(-2)^2` | `(-2)^2` | `4` |
| `2^-3` | `2^(-3)` | `0.125` |

Both `^` and `**` mean exponentiation. Powers group from the right and accept
a signed exponent. The operators `*`, `/`, `//`, and `%` share a precedence level and
group from the left. Addition and subtraction follow the same rule at a lower
precedence. Unary `+` preserves the value and unary `-` negates it.

## Floor division and modulo

Floor division (`//`) rounds the quotient down toward negative infinity.
Modulo (`%`) gives the remainder, which has the divisor's sign when nonzero.
For integers and a nonzero divisor, `a == (a // b) * b + a % b`.

| Expression | Result |
| --- | --- |
| `17 // 5` | `3` |
| `17 % 5` | `2` |
| `-17 // 5` | `-4` |
| `-17 % 5` | `3` |
| `17 % -5` | `-3` |
| `7.5 // 2` | `3.0` |

Both operators return a float when either operand is a float. They reject
zero divisors.

## Numeric results

Division uses Python's true division, so `4 / 2` returns `2.0`. Decimal
calculations use binary floating point. For example, `0.1 + 0.2` returns
`0.30000000000000004`. Results are always real numbers.

A fractional power of a negative number, such as `(-1)^0.5`, is an error. This
includes `(-8)^(1/3)`, because `1 / 3` is a rounded decimal. Use
[`cbrt(-8)`](math-functions.md) for a real cube root.

## Common mistakes

| Input | Try instead | Reason |
| --- | --- | --- |
| `2(3 + 4)` | `2 * (3 + 4)` | Multiplication requires an operator |
| `([4 + 2)]` | `([4 + 2])` | Close the square bracket first |
| `1,000` | `1000` | Number separators are unsupported |
| `2pi` | `2 * pi` | [Constants](math-functions.md) require explicit multiplication |
| `2 **` | `2 ** 3` | A binary operator needs a right operand |

Use these expressions on the [command line](command-line.md), at the
[prompt](interactive.md), or through the
[Python API](python-api.md).
