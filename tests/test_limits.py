import pytest

from pycalc import calculate, parse_source
from pycalc.limits import MAX_INTEGER_BITS, MAX_SOURCE_CHARS


def test_input_limit() -> None:
    assert calculate("1".ljust(MAX_SOURCE_CHARS)) == 1
    with pytest.raises(ValueError, match="characters"):
        parse_source("1".ljust(MAX_SOURCE_CHARS + 1))


def test_power_boundary() -> None:
    assert calculate(f"2^{MAX_INTEGER_BITS - 1}") == 1 << (MAX_INTEGER_BITS - 1)
    assert calculate("(-1)^1000000000000") == 1
    assert calculate("2^-4") == 0.0625


@pytest.mark.parametrize("source", ["2^2^40", "9**999999999", "2^40000 * 2^40000"])
def test_oversized_result(source: str) -> None:
    with pytest.raises(OverflowError, match="bits"):
        calculate(source)


@pytest.mark.parametrize("source", ["1e999", "1e308 * 2"])
def test_nonfinite(source: str) -> None:
    with pytest.raises(OverflowError, match="non-finite"):
        calculate(source)
