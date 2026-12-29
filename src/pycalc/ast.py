"""Immutable nodes that make up a syntax tree."""

from __future__ import annotations

from dataclasses import dataclass

from .operators import BinaryOp, UnaryOp
from .operators import Number as Number


@dataclass(frozen=True, slots=True)
class LiteralNode:
    """A number."""

    value: Number


@dataclass(frozen=True, slots=True)
class UnaryNode:
    """A leading sign applied to one operand."""

    op: UnaryOp
    operand: Node


@dataclass(frozen=True, slots=True)
class BinaryNode:
    """An operator applied to a left and a right operand."""

    op: BinaryOp
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class NameNode:
    """A built-in constant, or ``ans``."""

    name: str


@dataclass(frozen=True, slots=True)
class CallNode:
    """A function call with its arguments in order."""

    name: str
    arguments: tuple[Node, ...]


type Node = LiteralNode | UnaryNode | BinaryNode | NameNode | CallNode


def format_tree(node: Node) -> str:
    """Compatibility entry point for the original tree formatter."""
    from .formatters.tree import format_tree as render

    return render(node)
