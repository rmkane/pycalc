import pytest

from pycalc import Number, calculate


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("2 + 3 * 4", 14),
        ("(2 + 3) * 4", 20),
        ("8 / 4 / 2", 1),
        ("5 - 3 - 1", 1),
        ("-2^2", -4),
        ("2 ** 3 ^ 2", 512),
        ("2^-3", 0.125),
        ("+.5e2", 50),
        ("(-1)^.5", 1j),
    ],
)
def test_calculate(source: str, expected: Number) -> None:
    assert calculate(source) == pytest.approx(expected)


@pytest.mark.parametrize("source", ["", "2 +", "(3", "1 2", "2 @ 3"])
def test_invalid_expression(source: str) -> None:
    with pytest.raises(ValueError):
        calculate(source)
