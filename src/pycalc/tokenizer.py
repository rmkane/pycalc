import re

Tokens = tuple[str, ...]

NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
TOKEN = re.compile(rf"{NUMBER}|\*\*|[+\-*/^()]|\S")


def tokenize(source: str) -> Tokens:
    return tuple(TOKEN.findall(source))
