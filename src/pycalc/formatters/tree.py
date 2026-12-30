"""The default indented tree format."""

from collections.abc import Iterator
from typing import assert_never

from ..ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode


def format_tree(node: Node) -> str:
    """Render a syntax tree in operand order."""
    return "\n".join(_tree_lines(node, "", ""))


def _tree_lines(node: Node, prefix: str, branch: str) -> Iterator[str]:
    match node:
        case LiteralNode(value):
            yield f"{prefix}{branch}LiteralNode({value!r})"
            return
        case NameNode(name):
            yield f'{prefix}{branch}NameNode("{name}")'
            return
        case CallNode(op, arguments):
            children: tuple[Node, ...] = arguments
        case UnaryNode(op, operand):
            children = (operand,)
        case BinaryNode(op, left, right):
            children = (left, right)
        case _:
            assert_never(node)

    yield f'{prefix}{branch}{type(node).__name__}("{op}")'
    if branch:
        prefix += "│   " if branch == "├── " else "    "
    for index, child in enumerate(children):
        connector = "└── " if index == len(children) - 1 else "├── "
        yield from _tree_lines(child, prefix, connector)
