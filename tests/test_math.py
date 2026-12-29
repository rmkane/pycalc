import json
import math

import pytest

from pycalc import ExpressionError, calculate, parse_source
from pycalc.ast import CallNode, NameNode
from pycalc.cli import main
from pycalc.formatters import FORMATTERS, format_ast
from pycalc.tokenizer import tokenize


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("pi", math.pi),
        ("2*pi-tau", 0),
        ("log(e)", 1),
        ("cos(pi)", -1),
        ("sin(pi/2)", 1),
        ("sqrt(2+7)^2", 9),
        ("-sqrt(4)", -2),
        ("sqrt(sqrt(16))", 2),
        ("1e3 + e", 1000 + math.e),
        ("cbrt(-8)", -2),
        ("exp(1)", math.e),
        ("log10(1000)", 3),
        ("tan(pi/4)", 1),
        ("asin(1)", math.pi / 2),
        ("acos(-1)", math.pi),
        ("atan(1)", math.pi / 4),
        ("hypot(3, 4)", 5),
        ("hypot(hypot(2, 3), 2*3)", 7),
        ("atan2(1, -1)", 3 * math.pi / 4),
        ("min(2, -3)", -3),
        ("max(2, 1+3)", 4),
        ("floor(-2.5)", -3),
        ("ceil(-2.5)", -2),
        ("degrees(pi)", 180),
        ("radians(180)", math.pi),
    ],
)
def test_math(source: str, expected: float) -> None:
    assert calculate(source) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("source", "column"),
    [
        (" PI", 2),
        ("sqrt", 5),
        ("sqrt()", 6),
        ("sin(1,2)", 6),
        ("log(1]", 6),
        ("2e", 2),
        ("2pi", 2),
        ("2π", 2),
        ("π(2)", 2),
        ("pi(2)", 3),
        ("hypot()", 7),
        ("hypot(3)", 8),
        ("hypot(3,)", 9),
        ("hypot(,3)", 7),
        ("hypot(3 4)", 9),
        ("hypot(3", 8),
        ("hypot(3,4", 10),
        ("hypot(3,4,5)", 10),
        ("x.y", 1),
        ("__import__(1)", 1),
    ],
)
def test_invalid_calls(source: str, column: int) -> None:
    with pytest.raises(ExpressionError) as exc:
        calculate(source)
    assert exc.value.column == column


@pytest.mark.parametrize("source", ["log(0)", "sqrt(-1)", "asin(2)", "log10(0)", "ans"])
def test_domain(source: str) -> None:
    with pytest.raises(ValueError):
        calculate(source)


@pytest.mark.parametrize(("symbol", "name"), [("π", "pi"), ("τ", "tau")])
def test_constant_symbols(symbol: str, name: str) -> None:
    assert parse_source(symbol) == NameNode(name)
    assert calculate(f"2*{symbol}") == calculate(f"2*{name}")


@pytest.mark.parametrize("source", ["abs(-3)", "floor(3.7)", "ceil(2.1)", "max(3, 2)"])
def test_integer_results(source: str) -> None:
    result = calculate(source)
    assert result == 3 and isinstance(result, int)


@pytest.mark.parametrize("source", ["exp(1000)", "sin(10^400)", "hypot(10^400, 1)"])
def test_function_overflow(source: str) -> None:
    with pytest.raises(OverflowError, match="too large for a float"):
        calculate(source)


def test_call_ast() -> None:
    assert tokenize("1e3+log(e)") == ("1e3", "+", "log", "(", "e", ")")
    node = parse_source("log(e)")
    assert node == CallNode("log", (NameNode("e"),))
    assert json.loads(format_ast(node, "json")) == {
        "type": "call",
        "name": "log",
        "arguments": [{"type": "name", "name": "e"}],
    }
    for name in FORMATTERS:
        assert "log" in format_ast(node, name)
    assert format_ast(node, "sexpr") == "(log e)"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("-sqrt(4)", "-2.0\n"),
        ("-pi + pi", "0.0\n"),
        ("-exp(0)", "-1.0\n"),
        ("-π + pi", "0.0\n"),
    ],
)
def test_signed_name_argument(
    source: str, expected: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([source]) == 0
    assert capsys.readouterr().out == expected


@pytest.mark.parametrize(
    ("source", "message"),
    [("2 * foo", "unknown name 'foo'"), ("foo(2)", "unknown function 'foo'")],
)
def test_unknown_names(source: str, message: str) -> None:
    with pytest.raises(ExpressionError, match=message):
        calculate(source)
