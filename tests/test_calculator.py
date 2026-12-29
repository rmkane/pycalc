import sys

import pytest

from pycalc import ExpressionError, Number, calculate


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("2 + 3 * 4", 14),
        ("([4+2]-8)*9", -18),
        ("{[2 + (3 * 4)] // 3} % 3", 1),
        ("[2 + 3] ** 2", 25),
        ("17 // 5", 3),
        ("-17 // 5", -4),
        ("-17 % 5", 3),
        ("17 % -5", -3),
        ("7.5 // 2", 3.0),
        ("7.5 % 2", 1.5),
        ("8 // 3 * 2", 4),
        ("2 + 17 % 3 ** 2", 10),
        ("(2 + 3) * 4", 20),
        ("8 / 4 / 2", 1),
        ("5 - 3 - 1", 1),
        ("-2^2", -4),
        ("2 ** 3 ^ 2", 512),
        ("2^-3", 0.125),
        ("+.5e2", 50),
    ],
)
def test_calculate(source: str, expected: Number) -> None:
    assert calculate(source) == pytest.approx(expected)


@pytest.mark.parametrize("source", ["", "2 +", "(3", "1 2", "2 @ 3"])
def test_invalid_expression(source: str) -> None:
    with pytest.raises(ValueError):
        calculate(source)


@pytest.mark.parametrize(
    ("source", "message", "line", "column"),
    [
        ("", "expected a number", 1, 1),
        ("(2 + 3  \n", "expected ')'", 1, 7),
        ("2 +\n  * 3", "got '*'", 2, 3),
        ("2 ** 2 **", "expected a number", 1, 10),
        ("2 2", "expected an operator", 1, 3),
        ("3(4)", "expected an operator", 1, 2),
        ("(1))", "unmatched ')'", 1, 4),
        ("3 @ 4", "unexpected token", 1, 3),
    ],
)
def test_error_location(source: str, message: str, line: int, column: int) -> None:
    with pytest.raises(ExpressionError) as exc:
        calculate(source)
    assert message in str(exc.value)
    assert (exc.value.line, exc.value.column) == (line, column)
    assert exc.value.text == source.split("\n")[line - 1]


def test_oversized_integer() -> None:
    limit = sys.get_int_max_str_digits()
    if not limit:
        pytest.skip("Python integer digit limit disabled")
    with pytest.raises(ExpressionError, match="integer literal is too long") as exc:
        calculate("1 + " + "9" * (limit + 1))
    assert exc.value.column == 5


@pytest.mark.parametrize("source", ["1//0", "1%0", "1//0.0", "1%0.0"])
def test_zero_divisor(source: str) -> None:
    with pytest.raises(ZeroDivisionError):
        calculate(source)


@pytest.mark.parametrize("source", ["(-1)^.5", "(-8)^(1/3)", "(-4)^-.5"])
def test_fractional_power_of_negative(source: str) -> None:
    with pytest.raises(ValueError, match="fractional power"):
        calculate(source)


def test_integral_float_power_of_negative() -> None:
    assert calculate("(-2)^3.0") == -8


@pytest.mark.parametrize("source", ["[]", "{}", "[2", "{4]", "1}", "2[3]", "[2]{3}"])
def test_invalid_grouping(source: str) -> None:
    with pytest.raises(ExpressionError):
        calculate(source)


@pytest.mark.parametrize(("a", "b"), [(17, 5), (-17, 5), (17, -5), (-17, -5)])
def test_integer_remainder_identity(a: int, b: int) -> None:
    quotient = calculate(f"{a} // {b}")
    remainder = calculate(f"{a} % {b}")
    assert isinstance(quotient, int)
    assert isinstance(remainder, int)
    assert (quotient, remainder) == divmod(a, b)
    assert a == quotient * b + remainder
