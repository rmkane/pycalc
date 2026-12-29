import json
from typing import cast
from xml.etree import ElementTree as ET

import pytest

from pycalc import parse_source
from pycalc.ast import LiteralNode, Node, format_tree
from pycalc.formatters import format_ast

EXAMPLE = parse_source("-2 / 0")


def test_default_tree() -> None:
    assert format_ast(EXAMPLE) == format_tree(EXAMPLE)


def test_json_preserves_operands() -> None:
    assert json.loads(format_ast(EXAMPLE, "json")) == {
        "type": "binary",
        "operator": "/",
        "left": {
            "type": "unary",
            "operator": "-",
            "operand": {"type": "literal", "value": 2},
        },
        "right": {"type": "literal", "value": 0},
    }


def test_yaml_quotes_operators_and_preserves_scientific_notation() -> None:
    assert format_ast(parse_source("1e-8 * 4"), "yaml") == (
        'type: "binary"\noperator: "*"\n'
        'left:\n  type: "literal"\n  value: 1.0e-08\n'
        'right:\n  type: "literal"\n  value: 4'
    )


def test_xml_preserves_operand_roles() -> None:
    root = ET.fromstring(format_ast(EXAMPLE, "xml"))
    assert root.tag == "ast"
    assert root.findtext("operator") == "/"
    assert root.findtext("left/operand/value") == "2"
    assert root.findtext("right/value") == "0"


@pytest.mark.parametrize(
    ("name", "header", "left", "right"),
    [
        (
            "dot",
            "digraph AST {",
            'n0 -> n1 [label="left"];',
            'n0 -> n3 [label="right"];',
        ),
        ("mermaid", "flowchart TD", "n0 -->|left| n1", "n0 -->|right| n3"),
    ],
)
def test_graph_edges(name: str, header: str, left: str, right: str) -> None:
    diagram = format_ast(EXAMPLE, name)
    assert diagram.startswith(header)
    assert "operand" in diagram
    assert left in diagram and right in diagram


def test_sexpr() -> None:
    assert format_ast(EXAMPLE, "sexpr") == "(/ (- 2) 0)"


def test_unknown_format() -> None:
    with pytest.raises(ValueError, match="unknown AST format"):
        format_ast(EXAMPLE, "unknown")


def test_unknown_node() -> None:
    with pytest.raises(AssertionError):
        format_ast(cast(Node, object()), "json")


@pytest.mark.parametrize("value", [1j, float("inf")])
def test_json_rejects_unrepresentable_numbers(value: complex) -> None:
    with pytest.raises(ValueError):
        format_ast(LiteralNode(value), "json")
