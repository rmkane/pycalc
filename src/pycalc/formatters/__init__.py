"""Text formats for syntax trees."""

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Final

from ..ast import CallNode, LiteralNode, NameNode, Node, UnaryNode
from .graph import format_dot, format_mermaid
from .structured import format_json, format_xml, format_yaml
from .tree import format_tree


def format_sexpr(node: Node) -> str:
    """Render a tree in prefix notation, such as ``(+ 2 3)``."""
    if isinstance(node, LiteralNode):
        return repr(node.value)
    if isinstance(node, NameNode):
        return node.name
    if isinstance(node, CallNode):
        arguments = " ".join(map(format_sexpr, node.arguments))
        return f"({node.name} {arguments})"
    if isinstance(node, UnaryNode):
        return f"({node.op} {format_sexpr(node.operand)})"
    return f"({node.op} {format_sexpr(node.left)} {format_sexpr(node.right)})"


FORMATTERS: Final[Mapping[str, Callable[[Node], str]]] = MappingProxyType(
    {
        "tree": format_tree,
        "json": format_json,
        "yaml": format_yaml,
        "xml": format_xml,
        "dot": format_dot,
        "mermaid": format_mermaid,
        "sexpr": format_sexpr,
    }
)


def format_ast(node: Node, output_format: str = "tree") -> str:
    """Render an expression tree without evaluating it.

    ``output_format`` is one of the names in `FORMATTERS`.

    >>> from pycalc import parse_source
    >>> format_ast(parse_source("2 + 3 * 4"), "sexpr")
    '(+ 2 (* 3 4))'

    Raises:

    - ValueError for an unknown format, or a number that JSON or YAML cannot hold.
    - RecursionError for a tree that is too deep to render.
    """
    if output_format not in FORMATTERS:
        raise ValueError(f"unknown AST format: {output_format}")
    return FORMATTERS[output_format](node)
