import json
from typing import cast
from xml.etree import ElementTree as ET

import pytest

from pycalc import parse_source
from pycalc.ast import LiteralNode, Node, format_tree
from pycalc.formatters import FORMATTERS, format_ast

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


def test_json_rejects_nonfinite_numbers() -> None:
    with pytest.raises(ValueError):
        format_ast(LiteralNode(float("inf")), "json")


# The complete output of every format for one tree with all five node types.
EVERY_NODE = "-pi + hypot(3, -4.0)"
EXPECTED = {
    "sexpr": "(+ (- pi) (hypot 3 (- 4.0)))",
    "tree": """\
BinaryNode("+")
├── UnaryNode("-")
│   └── NameNode("pi")
└── CallNode("hypot")
    ├── LiteralNode(3)
    └── UnaryNode("-")
        └── LiteralNode(4.0)""",
    "json": """\
{
  "type": "binary",
  "operator": "+",
  "left": {
    "type": "unary",
    "operator": "-",
    "operand": {
      "type": "name",
      "name": "pi"
    }
  },
  "right": {
    "type": "call",
    "name": "hypot",
    "arguments": [
      {
        "type": "literal",
        "value": 3
      },
      {
        "type": "unary",
        "operator": "-",
        "operand": {
          "type": "literal",
          "value": 4.0
        }
      }
    ]
  }
}""",
    "yaml": """\
type: "binary"
operator: "+"
left:
  type: "unary"
  operator: "-"
  operand:
    type: "name"
    name: "pi"
right:
  type: "call"
  name: "hypot"
  arguments:
    - type: "literal"
      value: 3
    - type: "unary"
      operator: "-"
      operand:
        type: "literal"
        value: 4.0""",
    "xml": """\
<ast>
  <type>binary</type>
  <operator>+</operator>
  <left>
    <type>unary</type>
    <operator>-</operator>
    <operand>
      <type>name</type>
      <name>pi</name>
    </operand>
  </left>
  <right>
    <type>call</type>
    <name>hypot</name>
    <arguments>
      <argument>
        <type>literal</type>
        <value>3</value>
      </argument>
      <argument>
        <type>unary</type>
        <operator>-</operator>
        <operand>
          <type>literal</type>
          <value>4.0</value>
        </operand>
      </argument>
    </arguments>
  </right>
</ast>""",
    "dot": """\
digraph AST {
    n0 [label="+"];
    n1 [label="-"];
    n2 [label="pi"];
    n1 -> n2 [label="operand"];
    n0 -> n1 [label="left"];
    n3 [label="hypot"];
    n4 [label="3"];
    n3 -> n4 [label="argument 1"];
    n5 [label="-"];
    n6 [label="4.0"];
    n5 -> n6 [label="operand"];
    n3 -> n5 [label="argument 2"];
    n0 -> n3 [label="right"];
}""",
    "mermaid": """\
flowchart TD
    n0["+"]
    n1["-"]
    n2["pi"]
    n1 -->|operand| n2
    n0 -->|left| n1
    n3["hypot"]
    n4["3"]
    n3 -->|argument 1| n4
    n5["-"]
    n6["4.0"]
    n5 -->|operand| n6
    n3 -->|argument 2| n5
    n0 -->|right| n3""",
}


@pytest.mark.parametrize("name", FORMATTERS)
def test_complete_output(name: str) -> None:
    assert format_ast(parse_source(EVERY_NODE), name) == EXPECTED[name]


def test_single_argument_edge_is_not_numbered() -> None:
    assert "n0 -->|argument| n1" in format_ast(parse_source("sin(0)"), "mermaid")
