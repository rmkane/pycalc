import doctest
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from markdown_it import MarkdownIt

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
