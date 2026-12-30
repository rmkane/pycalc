import pytest

from pycalc import ExpressionError, calculate
from pycalc.calculator import parse_with_names
from pycalc.operators import Number
from pycalc.suggestions import closest_name


@pytest.mark.parametrize(
    ("name", "expected"),
    [("sqr", "sqrt"), ("SQRT", "sqrt"), ("radiu", "Radius"), ("x", None), ("", None)],
)
def test_closest_name(name: str, expected: str | None) -> None:
    assert closest_name(name, ["sin", "sqrt", "Radius"]) == expected


def test_closest_name_without_candidates() -> None:
    assert closest_name("sqr", []) is None


@pytest.mark.parametrize(
    ("source", "names", "message"),
    [
        ("sqr(2)", None, "unknown function 'sqr' (did you mean 'sqrt'?)"),
        ("sqr", None, "unknown name 'sqr' (did you mean 'sqrt'?)"),
        ("PI", None, "unknown name 'PI' (did you mean 'pi'?)"),
        ("sqr", {}, "unassigned variable 'sqr' (did you mean 'sqrt'?)"),
        (
            "radiu",
            {"radius": 5},
            "unassigned variable 'radiu' (did you mean 'radius'?)",
        ),
        ("width(2)", {"widths": 5}, "unknown function 'width'"),
        ("pie(2)", {}, "unknown function 'pie'"),
        ("xyz", {"radius": 5}, "unassigned variable 'xyz'"),
    ],
)
def test_error_suggests_names_that_fit(
    source: str, names: dict[str, Number] | None, message: str
) -> None:
    with pytest.raises(ExpressionError) as caught:
        parse_with_names(source, names)
    assert str(caught.value) == f"{message} at line 1, column 1"


def test_suggestion_keeps_error_position() -> None:
    with pytest.raises(ExpressionError) as caught:
        calculate("2 +\n  sqr(4)")
    assert (caught.value.line, caught.value.column) == (2, 3)
