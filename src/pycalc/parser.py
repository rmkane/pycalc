import re
from collections.abc import Callable, Container
from types import MappingProxyType
from typing import Final, TypeGuard

from .ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode
from .errors import ParseError
from .functions import CONSTANT_ALIASES, CONSTANTS, FUNCTIONS
from .operators import (
    ADDITIVE_OPS,
    MULTIPLICATIVE_OPS,
    POWER_OPS,
    UNARY_OPERATORS,
    BinaryOp,
)
from .tokenizer import NUMBER_PATTERN, Tokens

type ParseResult = tuple[Node, int]
type Parser = Callable[[Tokens, int], ParseResult]

GROUPING_PAIRS: Final = MappingProxyType({"(": ")", "[": "]", "{": "}"})


def is_operator[T: str](token: str, operators: Container[T]) -> TypeGuard[T]:
    return token in operators


def peek(tokens: Tokens, pos: int) -> str:
    return tokens[pos] if pos < len(tokens) else ""


def parse_arguments(
    tokens: Tokens, pos: int, name: str
) -> tuple[tuple[Node, ...], int]:
    """Read exactly the arguments that name takes, starting at its bracket."""
    arity = FUNCTIONS[name].arity
    expected = "one argument" if arity == 1 else f"{arity} arguments"
    arguments: list[Node] = []
    while len(arguments) < arity:
        separator = peek(tokens, pos)
        if separator == ")":
            raise ParseError(f"{name} requires {expected}", pos)
        if arguments and separator != ",":
            raise ParseError(f"expected ',' after {name} argument", pos)
        if peek(tokens, pos + 1) in (")", ","):
            raise ParseError(f"{name} requires {expected}", pos + 1)
        argument, pos = parse_expression(tokens, pos + 1)
        arguments.append(argument)
    if peek(tokens, pos) == ",":
        raise ParseError(f"{name} takes only {expected}", pos)
    return tuple(arguments), pos


def parse_call(tokens: Tokens, pos: int) -> ParseResult:
    name = tokens[pos]
    if peek(tokens, pos + 1) != "(":
        raise ParseError(f"expected '(' after {name}", pos + 1)
    arguments, end = parse_arguments(tokens, pos + 1, name)
    if peek(tokens, end) != ")":
        raise ParseError(f"expected ')' after {name} argument", end)
    return CallNode(name, arguments), end + 1


def parse_primary(tokens: Tokens, pos: int) -> ParseResult:
    token = peek(tokens, pos)
    if token in FUNCTIONS:
        return parse_call(tokens, pos)
    name = CONSTANT_ALIASES.get(token, token)
    if name in CONSTANTS or name == "ans":
        return NameNode(name), pos + 1
    if token.isidentifier():
        raise ParseError(f"unknown name {token!r}", pos)
    if token in GROUPING_PAIRS:
        expected = GROUPING_PAIRS[token]
        node, pos = parse_expression(tokens, pos + 1)
        actual = peek(tokens, pos)
        if actual != expected:
            detail = f" but got {actual!r}" if actual else ""
            raise ParseError(f"expected {expected!r}{detail}", pos)
        return node, pos + 1
    if re.fullmatch(NUMBER_PATTERN, token):
        try:
            value = float(token) if any(c in token for c in ".eE") else int(token)
        except ValueError as error:
            raise ParseError("integer literal is too long", pos) from error
        return LiteralNode(value), pos + 1
    detail = f", got {token!r}" if token else ""
    raise ParseError(f"expected a number or opening bracket{detail}", pos)


def parse_power(tokens: Tokens, pos: int) -> ParseResult:
    left, pos = parse_primary(tokens, pos)
    op = peek(tokens, pos)
    if is_operator(op, POWER_OPS):
        right, pos = parse_unary(tokens, pos + 1)
        return BinaryNode(op, left, right), pos
    return left, pos


def parse_unary(tokens: Tokens, pos: int) -> ParseResult:
    op = peek(tokens, pos)
    if is_operator(op, UNARY_OPERATORS):
        operand, pos = parse_unary(tokens, pos + 1)
        return UnaryNode(op, operand), pos
    return parse_power(tokens, pos)


def parse_chain(
    tokens: Tokens,
    pos: int,
    operand: Parser,
    operators: tuple[BinaryOp, ...],
) -> ParseResult:
    left, pos = operand(tokens, pos)
    while is_operator(op := peek(tokens, pos), operators):
        right, pos = operand(tokens, pos + 1)
        left = BinaryNode(op, left, right)
    return left, pos


def parse_term(tokens: Tokens, pos: int) -> ParseResult:
    return parse_chain(tokens, pos, parse_unary, MULTIPLICATIVE_OPS)


def parse_expression(tokens: Tokens, pos: int) -> ParseResult:
    return parse_chain(tokens, pos, parse_term, ADDITIVE_OPS)


def parse(tokens: Tokens) -> Node:
    node, pos = parse_expression(tokens, 0)
    if pos != len(tokens):
        token = tokens[pos]
        if token in GROUPING_PAIRS.values():
            raise ParseError(f"unmatched {token!r}", pos)
        if (
            token.isidentifier()
            or token in GROUPING_PAIRS
            or re.fullmatch(NUMBER_PATTERN, token)
        ):
            raise ParseError(f"expected an operator before {token!r}", pos)
        raise ParseError(f"unexpected token {token!r}", pos)
    return node
