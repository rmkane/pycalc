from typing import cast

import pytest

from pycalc import parse_source
from pycalc.ast import Node, format_tree


def test_unary_root() -> None:
    assert format_tree(parse_source("-3")) == 'UnaryNode("-")\n└── LiteralNode(3)'


def test_reject_unknown_node() -> None:
    with pytest.raises(AssertionError):
        format_tree(cast(Node, object()))
