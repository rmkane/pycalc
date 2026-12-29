# Expression syntax and precedence

Use integers (`42`), decimals (`.5`, `2.`), or scientific notation (`1.5e-3`).
Whitespace between tokens is optional. Use parentheses to group expressions
and write multiplication explicitly, as in `2 * (3 + 4)`.

## How expressions group

| Expression | Grouping | Result |
| --- | --- | --- |
| `2 + 3 * 4` | `2 + (3 * 4)` | `14` |
| `8 / 4 / 2` | `(8 / 4) / 2` | `1.0` |
| `5 - 3 - 1` | `(5 - 3) - 1` | `1` |
| `2^3**2` | `2^(3**2)` | `512` |
| `-2^2` | `-(2^2)` | `-4` |
| `(-2)^2` | `(-2)^2` | `4` |
| `2^-3` | `2^(-3)` | `0.125` |

Both `^` and `**` mean exponentiation. Powers group from the right and accept
a signed exponent. Multiplication and division share a precedence level and
group from the left. Addition and subtraction follow the same rule at a lower
precedence. Unary `+` preserves the value and unary `-` negates it.

## Numeric results

Division uses Python's true division, so `4 / 2` returns `2.0`. Decimal
calculations use binary floating point. For example, `0.1 + 0.2` returns
`0.30000000000000004`. Fractional powers of negative numbers can produce
complex results, even though the input syntax has no complex literals.

## Common mistakes

| Input | Try instead | Reason |
| --- | --- | --- |
| `2(3 + 4)` | `2 * (3 + 4)` | Multiplication requires an operator |
| `1,000` | `1000` | Number separators are unsupported |
| `sqrt(9)` | `9 ** .5` | The grammar has no function calls |
| `2 **` | `2 ** 3` | A binary operator needs a right operand |

Use these expressions at the [prompt](command-line.md) or through the
[Python API](python-api.md).
