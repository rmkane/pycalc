"""Suggestions for misspelled names."""

from collections.abc import Iterable
from difflib import get_close_matches
from typing import Final

SIMILARITY_CUTOFF: Final = 0.7


def closest_name(name: str, candidates: Iterable[str]) -> str | None:
    """Return the most similar candidate, ignoring case, or None if none is close."""
    by_lowercase = {candidate.lower(): candidate for candidate in candidates}
    matches = get_close_matches(
        name.lower(), by_lowercase, n=1, cutoff=SIMILARITY_CUTOFF
    )
    return by_lowercase[matches[0]] if matches else None
