from __future__ import annotations

from dataclasses import dataclass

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


@dataclass(frozen=True, slots=True)
class NameNode:
    name: str


@dataclass(frozen=True, slots=True)
class CallNode:
    name: str
    arguments: tuple[Node, ...]


type Node = LiteralNode | UnaryNode | BinaryNode | NameNode | CallNode


def format_tree(node: Node) -> str:
    """Compatibility entry point for the original tree formatter."""
    from .formatters.tree import format_tree as render

    return render(node)
