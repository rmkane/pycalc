from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Number = int | float | complex
UnaryOp = Literal["+", "-"]
BinaryOp = Literal["+", "-", "*", "/", "^", "**"]


@dataclass(frozen=True)
class LiteralNode:
    value: Number


@dataclass(frozen=True)
class UnaryNode:
    op: UnaryOp
    operand: Node


@dataclass(frozen=True)
class BinaryNode:
    op: BinaryOp
    left: Node
    right: Node


Node = LiteralNode | UnaryNode | BinaryNode
