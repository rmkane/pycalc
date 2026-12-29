from pycalc.tokenizer import tokenize


def test_tokenize() -> None:
    assert tokenize(" .5e-2 ** 3 ") == (".5e-2", "**", "3")


def test_longest_operator_and_unknown_token() -> None:
    assert tokenize("1**2*3@") == ("1", "**", "2", "*", "3", "@")


def test_floor_division_is_one_token() -> None:
    assert tokenize("[9//2] % 3") == ("[", "9", "//", "2", "]", "%", "3")
    assert tokenize("/ /") == ("/", "/")
