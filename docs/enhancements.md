# Proposed calculator enhancements

These proposals describe future behavior. See [Expression syntax](expressions.md)
for what pycalc accepts today.

## Modulo and floor division

Add `%` and `//` to the multiplication and division precedence group. Evaluate
operators in this group from left to right. Keep `/` as true division.
Floor division rounds toward negative infinity, so the distinction from
truncation matters for negative inputs.

| Proposed expression | Result | Reason |
| --- | --- | --- |
| `17 // 5` | `3` | Whole groups of five |
| `17 % 5` | `2` | Remainder after three groups |
| `-17 // 5` | `-4` | Round down from −3.4 |
| `-17 % 5` | `3` | The remainder has the divisor's sign |
| `17 % -5` | `-3` | A negative divisor gives a negative remainder here |
| `7.5 // 2` | `3.0` | A float operand gives a float result |
| `8 // 3 * 2` | `4` | Group as `(8 // 3) * 2` |

For integers and nonzero `b`, test the identity
`a == (a // b) * b + a % b`. Both operators should raise `ZeroDivisionError`
for a zero divisor. Reject complex operands with a clear domain error.

Extend the binary operator type, precedence group, and evaluator mappings
in `operators.py`. The tokenizer already matches longer operators first.
Test that `//` stays one token and that `/ /` remains two tokens.

## Named constants

Recognize case-sensitive identifiers and start with `pi`, `e`, and `tau` from
Python's `math` module. Resolve them from a read-only mapping. Require explicit
multiplication, as in `2 * pi`. Report an unknown name at its first character.

Keep scientific notation intact. Test that `1e3` is a single number, `e` is
a constant, and `2e` requires an explicit multiplication sign.

## Function calls

Start with `sqrt(x)`, `sin(x)`, `cos(x)`, and `log(x)`. Use radians for angles
and the natural logarithm for `log`. Require parentheses and one real argument.
For this first version, report a domain error for `sqrt(-1)` or `log(0)`.

Parse a call as a primary expression. Represent the function name and its
argument in a call node. Resolve names through a fixed table of supported
functions. Reject attribute access and arbitrary Python calls.

| Proposed expression | Expected behavior |
| --- | --- |
| `sqrt(2 + 7)^2` | Evaluate the argument first and return `9.0` |
| `sin(pi / 2)` | Approximately `1.0` |
| `log(e)` | Approximately `1.0` |
| `sqrt()` | Identify the missing argument |
| `sqrt(4, 9)` | Explain that the function takes one argument |

## Verification

Follow the [evaluation pipeline](architecture.md) when adding tests. Check
token boundaries, tree shape, and numeric results separately. Use
`pytest.approx` for floating-point results. Verify failures through the
[Python API](python-api.md), the CLI, and a REPL session that continues
after an error. Update the expression reference as each feature ships.
