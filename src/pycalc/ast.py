from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import assert_never

from .operators import BinaryOp, UnaryOp
from .operators import Number as Number


@dataclass(frozen=True, slots=True)
class LiteralNode:
    value: Number


@dataclass(frozen=True, slots=True)
class UnaryNode:
    op: UnaryOp
    operand: Node


@dataclass(frozen=True, slots=True)
class BinaryNode:
    op: BinaryOp
    left: Node
    right: Node


type Node = LiteralNode | UnaryNode | BinaryNode


def format_tree(node: Node) -> str:
    """Render a syntax tree in operand order."""
    return "\n".join(_tree_lines(node, "", ""))


def _tree_lines(node: Node, prefix: str, branch: str) -> Iterator[str]:
    match node:
        case LiteralNode(value):
            yield f"{prefix}{branch}LiteralNode({value!r})"
            return
        case UnaryNode(op, operand):
            children: tuple[Node, ...] = (operand,)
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
