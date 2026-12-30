"""Data formats: JSON, YAML, and XML."""

import json
from collections.abc import Iterator
from typing import assert_never
from xml.etree import ElementTree as ET

from ..ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode

type Fields = dict[str, str | int | float | Fields | list[Fields]]


def _fields(node: Node) -> Fields:
    match node:
        case LiteralNode(value):
            return {"type": "literal", "value": value}
        case NameNode(name):
            return {"type": "name", "name": name}
        case CallNode(name, arguments):
            return {
                "type": "call",
                "name": name,
                "arguments": [_fields(argument) for argument in arguments],
            }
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
    """Render a tree as nested JSON objects."""
    return json.dumps(_fields(node), indent=2, allow_nan=False)


def _yaml_lines(fields: Fields, indent: str = "") -> Iterator[str]:
    # The AST schema uses only fixed keys, nested mappings, lists of
    # mappings, and scalar values.
    for key, value in fields.items():
        if isinstance(value, dict):
            yield f"{indent}{key}:"
            yield from _yaml_lines(value, indent + "  ")
        elif isinstance(value, list):
            yield f"{indent}{key}:"
            for item in value:
                first, *rest = _yaml_lines(item, indent + "    ")
                yield f"{indent}  - {first.lstrip()}"
                yield from rest
        else:
            scalar = json.dumps(value, allow_nan=False)
            # Older YAML readers require a decimal point in scientific notation.
            if isinstance(value, float) and "e" in scalar and "." not in scalar:
                scalar = scalar.replace("e", ".0e")
            yield f"{indent}{key}: {scalar}"


def format_yaml(node: Node) -> str:
    """Render a tree as nested YAML mappings."""
    return "\n".join(_yaml_lines(_fields(node)))


def _xml_fields(parent: ET.Element, fields: Fields) -> None:
    for key, value in fields.items():
        child = ET.SubElement(parent, key)
        if isinstance(value, dict):
            _xml_fields(child, value)
        elif isinstance(value, list):
            for item in value:
                _xml_fields(ET.SubElement(child, "argument"), item)
        else:
            child.text = str(value)


def format_xml(node: Node) -> str:
    """Render a tree as XML with an ``<ast>`` root."""
    root = ET.Element("ast")
    _xml_fields(root, _fields(node))
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")
