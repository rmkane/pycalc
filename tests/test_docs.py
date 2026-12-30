import doctest
import re
import shlex
from pathlib import Path
from types import ModuleType
from urllib.parse import unquote, urlsplit

import pytest
from markdown_it import MarkdownIt

import pycalc
from pycalc import calculate, calculator, formatters, parse_source
from pycalc.cli import main
from pycalc.formatters import format_ast

ROOT = Path(__file__).resolve().parents[1]
ARTICLES = sorted((ROOT / "docs").glob("*.md"))
README = ROOT / "README.md"
MARKDOWN = MarkdownIt()


def test_documentation_index() -> None:
    index = README.read_text(encoding="utf-8")
    for path in ARTICLES:
        assert f"]({path.relative_to(ROOT).as_posix()})" in index


def heading_ids(path: Path) -> set[str]:
    tokens = MARKDOWN.parse(path.read_text(encoding="utf-8"))
    return {
        re.sub(r"[^\w -]", "", tokens[i + 1].content.lower()).replace(" ", "-")
        for i, token in enumerate(tokens)
        if token.type == "heading_open"
    }


@pytest.mark.parametrize(
    "path", [README, ROOT / "CHANGELOG.md", *ARTICLES], ids=lambda p: p.name
)
def test_documentation(path: Path) -> None:
    examples = []
    for token in MARKDOWN.parse(path.read_text(encoding="utf-8")):
        if token.type == "fence" and token.info == "pycon":
            examples.append(token.content)
        for item in token.children or []:
            if item.type not in {"link_open", "image"}:
                continue
            link = urlsplit(str(item.attrs.get("href") or item.attrs["src"]))
            if link.scheme or link.netloc:
                continue
            target = path.parent / unquote(link.path) if link.path else path
            assert target.exists(), target
            if link.fragment:
                assert unquote(link.fragment) in heading_ids(target), link
    if examples:
        test = doctest.DocTestParser().get_doctest(
            "\n".join(examples), {}, path.name, str(path), 0
        )
        assert doctest.DocTestRunner().run(test).failed == 0


def documented_results(path: Path) -> list[tuple[str, str]]:
    """Pair the first cell or Example cell with the Result cell in each table."""
    pairs = []
    header: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            header = []
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not header:
            header = cells
        elif "Result" in header and not cells[0].startswith("---"):
            source = header.index("Example") if "Example" in header else 0
            pairs.append((cells[source], cells[header.index("Result")]))
    return pairs


@pytest.mark.parametrize("name", ["expressions.md", "math-functions.md"])
def test_documented_results(name: str) -> None:
    results = documented_results(ROOT / "docs" / name)
    assert results
    for source, expected in results:
        assert str(calculate(source)) == expected, source


def test_documented_commands(capsys: pytest.CaptureFixture[str]) -> None:
    prompt = "$ uv run pycalc "
    examples = [
        token.content.removeprefix(prompt).split("\n", 1)
        for path in ARTICLES
        for token in MARKDOWN.parse(path.read_text(encoding="utf-8"))
        if token.type == "fence" and token.content.startswith(prompt)
    ]
    assert examples
    for command, expected in examples:
        assert main(shlex.split(command)) == 0
        assert capsys.readouterr().out == expected, command


@pytest.mark.parametrize("module", [pycalc, calculator, formatters])
def test_docstring_examples(module: ModuleType) -> None:
    results = doctest.testmod(module)
    assert results.attempted
    assert results.failed == 0


def test_architecture_tree() -> None:
    article = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    assert format_ast(parse_source("2 + 3 * 4")) in article
