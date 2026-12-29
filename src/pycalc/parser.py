import re
from collections.abc import Callable, Container, Mapping
from types import MappingProxyType
from typing import Final, TypeGuard

from .ast import BinaryNode, CallNode, LiteralNode, NameNode, Node, UnaryNode
from .errors import ParseError
from .functions import CONSTANT_ALIASES, CONSTANTS, FUNCTIONS, PREVIOUS_RESULT
from .operators import (
    ADDITIVE_OPS,
    MULTIPLICATIVE_OPS,
    POWER_OPS,
    UNARY_OPERATORS,
    BinaryOp,
    Number,
)
from .tokenizer import NUMBER_PATTERN, Tokens

type ParseResult = tuple[Node, int]
type Names = Mapping[str, Number]
type Parser = Callable[[Tokens, int, Names | None], ParseResult]

GROUPING_PAIRS: Final = MappingProxyType({"(": ")", "[": "]", "{": "}"})


def is_operator[T: str](token: str, operators: Container[T]) -> TypeGuard[T]:
    return token in operators


def peek(tokens: Tokens, pos: int) -> str:
    return tokens[pos] if pos < len(tokens) else ""


def describe_unknown_name(name: str, names: Names | None, is_call: bool) -> str:
    if is_call:
        return f"unknown function {name!r}"
    if names is None:
        return f"unknown name {name!r}"
    return f"unassigned variable {name!r}"


def parse_arguments(
    tokens: Tokens, pos: int, names: Names | None, name: str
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
        argument, pos = parse_expression(tokens, pos + 1, names)
        arguments.append(argument)
    if peek(tokens, pos) == ",":
        raise ParseError(f"{name} takes only {expected}", pos)
    return tuple(arguments), pos


def parse_call(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    name = tokens[pos]
    if peek(tokens, pos + 1) != "(":
        raise ParseError(f"expected '(' after {name}", pos + 1)
    arguments, end = parse_arguments(tokens, pos + 1, names, name)
    if peek(tokens, end) != ")":
        raise ParseError(f"expected ')' after {name} argument", end)
    return CallNode(name, arguments), end + 1


def parse_name(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    token = tokens[pos]
    name = CONSTANT_ALIASES.get(token, token)
    if name in CONSTANTS or name == PREVIOUS_RESULT:
        return NameNode(name), pos + 1
    if names and name in names:
        return LiteralNode(names[name]), pos + 1
    is_call = peek(tokens, pos + 1) == "("
    raise ParseError(describe_unknown_name(name, names, is_call), pos)


def parse_group(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    expected = GROUPING_PAIRS[tokens[pos]]
    node, end = parse_expression(tokens, pos + 1, names)
    actual = peek(tokens, end)
    if actual != expected:
        detail = f" but got {actual!r}" if actual else ""
        raise ParseError(f"expected {expected!r}{detail}", end)
    return node, end + 1


def parse_number(tokens: Tokens, pos: int) -> ParseResult:
    token = tokens[pos]
    try:
        value = float(token) if any(c in token for c in ".eE") else int(token)
    except ValueError as error:
        raise ParseError("integer literal is too long", pos) from error
    return LiteralNode(value), pos + 1


def parse_primary(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    token = peek(tokens, pos)
    if token in FUNCTIONS:
        return parse_call(tokens, pos, names)
    if token.isidentifier():
        return parse_name(tokens, pos, names)
    if token in GROUPING_PAIRS:
        return parse_group(tokens, pos, names)
    if re.fullmatch(NUMBER_PATTERN, token):
        return parse_number(tokens, pos)
    detail = f", got {token!r}" if token else ""
    raise ParseError(f"expected a number or opening bracket{detail}", pos)


def parse_power(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    left, pos = parse_primary(tokens, pos, names)
    op = peek(tokens, pos)
    if is_operator(op, POWER_OPS):
        right, pos = parse_unary(tokens, pos + 1, names)
        return BinaryNode(op, left, right), pos
    return left, pos


def parse_unary(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    op = peek(tokens, pos)
    if is_operator(op, UNARY_OPERATORS):
        operand, pos = parse_unary(tokens, pos + 1, names)
        return UnaryNode(op, operand), pos
    return parse_power(tokens, pos, names)


def parse_chain(
    tokens: Tokens,
    pos: int,
    names: Names | None,
    operand: Parser,
    operators: tuple[BinaryOp, ...],
) -> ParseResult:
    left, pos = operand(tokens, pos, names)
    while is_operator(op := peek(tokens, pos), operators):
        right, pos = operand(tokens, pos + 1, names)
        left = BinaryNode(op, left, right)
    return left, pos


def parse_term(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    return parse_chain(tokens, pos, names, parse_unary, MULTIPLICATIVE_OPS)


def parse_expression(tokens: Tokens, pos: int, names: Names | None) -> ParseResult:
    return parse_chain(tokens, pos, names, parse_term, ADDITIVE_OPS)


def parse(tokens: Tokens, names: Names | None = None) -> Node:
    """Build a syntax tree, replacing each variable in names with its value.

    Pass None where variables are unsupported.
    """
    node, pos = parse_expression(tokens, 0, names)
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
