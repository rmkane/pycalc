"""Representative expressions with their syntax trees and printed answers."""

import math
from typing import NamedTuple

import pytest

from pycalc import calculate, parse_source
from pycalc.ast import BinaryNode, CallNode, LiteralNode, NameNode, UnaryNode
from pycalc.formatters import format_ast
from pycalc.functions import CONSTANTS, FUNCTIONS
from pycalc.operators import BINARY_OPERATORS
from pycalc.output import format_number
from pycalc.tokenizer import tokenize


class Example(NamedTuple):
    source: str
    tree: str  # Prefix notation: (operator operands...)
    answer: str  # Exact text, so 2 and 2.0 are different answers.


EXAMPLES = [
    # Literals
    Example("42", "42", "42"),
    Example("007", "7", "7"),
    Example(".5", "0.5", "0.5"),
    Example("2.", "2.0", "2.0"),
    Example("1.5e-3", "0.0015", "0.0015"),
    Example("1E3", "1000.0", "1000.0"),
    # Each operator, with integer and float results
    Example("2 + 3", "(+ 2 3)", "5"),
    Example("2 + 3.0", "(+ 2 3.0)", "5.0"),
    Example("2 - 3", "(- 2 3)", "-1"),
    Example("2 * 3", "(* 2 3)", "6"),
    Example("4 / 2", "(/ 4 2)", "2.0"),
    Example("7 // 2", "(// 7 2)", "3"),
    Example("7.5 // 2", "(// 7.5 2)", "3.0"),
    Example("7 % 4", "(% 7 4)", "3"),
    Example("7.5 % 2", "(% 7.5 2)", "1.5"),
    Example("2 ^ 10", "(^ 2 10)", "1024"),
    Example("2 ** 10", "(** 2 10)", "1024"),
    Example("4 ^ 0.5", "(^ 4 0.5)", "2.0"),
    # Precedence
    Example("2 + 3 * 4", "(+ 2 (* 3 4))", "14"),
    Example("2 * 3 + 4", "(+ (* 2 3) 4)", "10"),
    Example("20 - 6 / 3", "(- 20 (/ 6 3))", "18.0"),
    Example("2 * 3 ^ 2", "(* 2 (^ 3 2))", "18"),
    Example("2 ^ 3 * 2", "(* (^ 2 3) 2)", "16"),
    Example("2 + 17 % 3 ** 2", "(+ 2 (% 17 (** 3 2)))", "10"),
    # Associativity
    Example("10 - 4 - 3", "(- (- 10 4) 3)", "3"),
    Example("10 - 4 + 3", "(+ (- 10 4) 3)", "9"),
    Example("16 / 4 / 2", "(/ (/ 16 4) 2)", "2.0"),
    Example("8 // 3 * 2", "(* (// 8 3) 2)", "4"),
    Example("2 ^ 3 ** 2", "(^ 2 (** 3 2))", "512"),
    # Unary signs
    Example("-5", "(- 5)", "-5"),
    Example("+5", "(+ 5)", "5"),
    Example("--5", "(- (- 5))", "5"),
    Example("-2 ^ 2", "(- (^ 2 2))", "-4"),
    Example("2 ^ -1", "(^ 2 (- 1))", "0.5"),
    Example("2 ^ -1 ^ 2", "(^ 2 (- (^ 1 2)))", "0.5"),
    Example("2 - -3", "(- 2 (- 3))", "5"),
    Example("2 * -3", "(* 2 (- 3))", "-6"),
    Example("-7 // 2", "(// (- 7) 2)", "-4"),
    Example("-7 % 4", "(% (- 7) 4)", "1"),
    Example("7 % -4", "(% 7 (- 4))", "-1"),
    # Grouping
    Example("(5)", "5", "5"),
    Example("(2 + 3) * 4", "(* (+ 2 3) 4)", "20"),
    Example("10 - (4 - 3)", "(- 10 (- 4 3))", "9"),
    Example("(-2) ^ 2", "(^ (- 2) 2)", "4"),
    Example("(2 ^ 3) ^ 2", "(^ (^ 2 3) 2)", "64"),
    Example("{[2 + (3 * 4)] // 3} % 3", "(% (// (+ 2 (* 3 4)) 3) 3)", "1"),
    Example(" 2\n+\t3 ", "(+ 2 3)", "5"),
    # Constants
    Example("pi", "pi", "3.141592653589793"),
    Example("τ / π", "(/ tau pi)", "2.0"),
    Example("e - e", "(- e e)", "0.0"),
    # Each function
    Example("abs(-3)", "(abs (- 3))", "3"),
    Example("abs(-2.5)", "(abs (- 2.5))", "2.5"),
    Example("floor(-2.5)", "(floor (- 2.5))", "-3"),
    Example("ceil(-2.5)", "(ceil (- 2.5))", "-2"),
    Example("ceil(4)", "(ceil 4)", "4"),
    Example("min(2, -3)", "(min 2 (- 3))", "-3"),
    Example("max(2.5, 1)", "(max 2.5 1)", "2.5"),
    Example("sqrt(9)", "(sqrt 9)", "3.0"),
    Example("cbrt(-8)", "(cbrt (- 8))", "-2.0"),
    Example("hypot(3, 4)", "(hypot 3 4)", "5.0"),
    Example("exp(0)", "(exp 0)", "1.0"),
    Example("log(1)", "(log 1)", "0.0"),
    Example("log10(1000)", "(log10 1000)", "3.0"),
    Example("sin(0)", "(sin 0)", "0.0"),
    Example("cos(0)", "(cos 0)", "1.0"),
    Example("tan(0)", "(tan 0)", "0.0"),
    Example("asin(0)", "(asin 0)", "0.0"),
    Example("acos(1)", "(acos 1)", "0.0"),
    Example("atan(0)", "(atan 0)", "0.0"),
    Example("atan2(0, 1)", "(atan2 0 1)", "0.0"),
    Example("degrees(pi)", "(degrees pi)", "180.0"),
    Example("radians(0)", "(radians 0)", "0.0"),
    # Calls within larger expressions
    Example("-sqrt(9) ^ 2", "(- (^ (sqrt 9) 2))", "-9.0"),
    Example("2 * max(1, 2 + 3)", "(* 2 (max 1 (+ 2 3)))", "10"),
    Example("max(1, min(9, 5))", "(max 1 (min 9 5))", "5"),
    Example("sqrt((1 + 2) * 3)", "(sqrt (* (+ 1 2) 3))", "3.0"),
]


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda example: example.source)
def test_example(example: Example) -> None:
    assert format_ast(parse_source(example.source), "sexpr") == example.tree
    assert format_number(calculate(example.source)) == example.answer


def test_examples_use_every_operator_and_name() -> None:
    # Fails when a new operator, constant, or function has no example.
    used = {token for example in EXAMPLES for token in tokenize(example.tree)}
    assert {*BINARY_OPERATORS, *CONSTANTS, *FUNCTIONS} <= used


def test_tree_contains_every_node_type() -> None:
    assert parse_source("-pi + hypot(3, 4.0)") == BinaryNode(
        "+",
        UnaryNode("-", NameNode("pi")),
        CallNode("hypot", (LiteralNode(3), LiteralNode(4.0))),
    )


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("0.1 + 0.2", 0.3),
        ("sin(pi / 6)", 0.5),
        ("cos(2 * pi / 3)", -0.5),
        ("tan(-pi / 4)", -1),
        ("atan2(1, 1)", math.pi / 4),
        ("atan2(1, -1)", 3 * math.pi / 4),
        ("atan2(-1, -1)", -3 * math.pi / 4),
        ("atan2(-1, 1)", -math.pi / 4),
        ("log(exp(2))", 2),
        ("sin(1)^2 + cos(1)^2", 1),
        ("sin(radians(30))", 0.5),
        # Cone surface: 15 pi for the side plus 9 pi for the base
        ("π*3*hypot(3, 4) + π*3^2", 24 * math.pi),
        # Hexagon with sides of length 2
        ("6 * 2^2 / (4 * tan(π/6))", 6 * math.sqrt(3)),
    ],
)
def test_rounded_answer(source: str, expected: float) -> None:
    assert calculate(source) == pytest.approx(expected)
