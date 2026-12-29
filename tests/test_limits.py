import contextlib

import pytest
from hypothesis import given
from hypothesis import strategies as st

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


@pytest.mark.parametrize("source", ["2.0^5000", "(10^400)^-1", "(-2.5)^5000.5"])
def test_float_power_overflow(source: str) -> None:
    with pytest.raises(OverflowError, match="too large for a float"):
        calculate(source)


def test_long_chain_is_not_deep_nesting() -> None:
    terms = 10_000
    assert calculate("+".join(["1"] * terms)) == terms
    assert calculate("1" + "*2/2" * terms) == 1


@given(st.integers(), st.integers().filter(bool))
def test_divmod_matches_python(a: int, b: int) -> None:
    assert (calculate(f"{a}//{b}"), calculate(f"{a}%{b}")) == divmod(a, b)


@given(st.text(alphabet="0123456789 ()[]{}+-*/%^@.e", max_size=80))
def test_malformed_input_has_predictable_errors(source: str) -> None:
    with contextlib.suppress(ValueError, ArithmeticError):
        calculate(source)
