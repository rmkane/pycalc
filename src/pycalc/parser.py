import re
from collections.abc import Callable
from typing import cast

from .ast import BinaryNode, BinaryOp, LiteralNode, Node, UnaryNode, UnaryOp
from .tokenizer import NUMBER, Tokens

ParseResult = tuple[Node, int]
Parser = Callable[[Tokens, int], ParseResult]


def peek(tokens: Tokens, pos: int) -> str:
    return tokens[pos] if pos < len(tokens) else ""


def parse_primary(tokens: Tokens, pos: int) -> ParseResult:
    token = peek(tokens, pos)
    if token == "(":
        node, pos = parse_expression(tokens, pos + 1)
        if peek(tokens, pos) != ")":
            raise ValueError("Expected closing parenthesis")
        return node, pos + 1
    if re.fullmatch(NUMBER, token):
        value = float(token) if any(c in token for c in ".eE") else int(token)
        return LiteralNode(value), pos + 1
    raise ValueError(f"Expected number or parenthesis, got {token!r}")


def parse_power(tokens: Tokens, pos: int) -> ParseResult:
    left, pos = parse_primary(tokens, pos)
    op = peek(tokens, pos)
    if op == "^" or op == "**":
        right, pos = parse_unary(tokens, pos + 1)
        return BinaryNode(cast(BinaryOp, op), left, right), pos
    return left, pos


def parse_unary(tokens: Tokens, pos: int) -> ParseResult:
    op = peek(tokens, pos)
    if op == "+" or op == "-":
        operand, pos = parse_unary(tokens, pos + 1)
        return UnaryNode(cast(UnaryOp, op), operand), pos
    return parse_power(tokens, pos)


def parse_chain(
    tokens: Tokens,
    pos: int,
    operand: Parser,
    operators: tuple[BinaryOp, ...],
) -> ParseResult:
    left, pos = operand(tokens, pos)
    while (op := peek(tokens, pos)) in operators:
        right, pos = operand(tokens, pos + 1)
        left = BinaryNode(cast(BinaryOp, op), left, right)
    return left, pos


def parse_term(tokens: Tokens, pos: int) -> ParseResult:
    return parse_chain(tokens, pos, parse_unary, ("*", "/"))


def parse_expression(tokens: Tokens, pos: int) -> ParseResult:
    return parse_chain(tokens, pos, parse_term, ("+", "-"))


def parse(tokens: Tokens) -> Node:
    node, pos = parse_expression(tokens, 0)
    if pos != len(tokens):
        raise ValueError(f"Unexpected token: {tokens[pos]!r}")
    return node
