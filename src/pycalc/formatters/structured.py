import json
from collections.abc import Iterator
from typing import assert_never
from xml.etree import ElementTree as ET

from ..ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode

type Fields = dict[str, str | int | float | Fields]


def _fields(node: Node) -> Fields:
    match node:
        case LiteralNode(value):
            if isinstance(value, complex):
                raise ValueError("structured output requires real literals")
            return {"type": "literal", "value": value}
        case NameNode(name):
            return {"type": "name", "name": name}
        case CallNode(name, argument):
            return {"type": "call", "name": name, "argument": _fields(argument)}
        case UnaryNode(op, operand):
            return {"type": "unary", "operator": op, "operand": _fields(operand)}
        case BinaryNode(op, left, right):
            return {
                "type": "binary",
                "operator": op,
                "left": _fields(left),
                "right": _fields(right),
            }
        case _:
            assert_never(node)


def format_json(node: Node) -> str:
    return json.dumps(_fields(node), indent=2, allow_nan=False)


def _yaml_lines(fields: Fields, indent: str = "") -> Iterator[str]:
    # The AST schema uses only fixed keys, nested mappings and scalar values.
    for key, value in fields.items():
        if isinstance(value, dict):
            yield f"{indent}{key}:"
            yield from _yaml_lines(value, indent + "  ")
        else:
            scalar = json.dumps(value, allow_nan=False)
            # Older YAML readers require a decimal point in scientific notation.
            if isinstance(value, float) and "e" in scalar and "." not in scalar:
                scalar = scalar.replace("e", ".0e")
            yield f"{indent}{key}: {scalar}"


def format_yaml(node: Node) -> str:
    return "\n".join(_yaml_lines(_fields(node)))


def _xml_fields(parent: ET.Element, fields: Fields) -> None:
    for key, value in fields.items():
        child = ET.SubElement(parent, key)
        if isinstance(value, dict):
            _xml_fields(child, value)
        else:
            child.text = str(value)


def format_xml(node: Node) -> str:
    root = ET.Element("ast")
    _xml_fields(root, _fields(node))
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")
