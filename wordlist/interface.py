"""wordlist module — hides the decision of word-list source and cleaning rules.

Public interface (contract):
    load_list(path: str) -> list[str]
        Load and clean the accepted word list from a file.
        Returns a sorted, deduplicated list of lowercase words, letters only,
        length 3 to 16 inclusive. Raises FileNotFoundError / ValueError on bad input.

    clean(words: Iterable[str]) -> list[str]
        Pure cleaning: lowercase, strip non-letters, length 3-16, deduplicate, sort.
        Does not touch the filesystem.

    has_word(word: str, vocabulary: Collection[str]) -> bool
        O(1) membership check. word must already be cleaned (lowercase, letters only).

Only interface.py is imported across folders. Nothing imports loader.py internals.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from typing import Final

MIN_LENGTH: Final[int] = 3
MAX_LENGTH: Final[int] = 16


def load_list(path: str) -> list[str]:
    """Load and clean the accepted word list from a file path."""
    raise NotImplementedError("wordlist.load_list is not implemented yet")


def clean(words: Iterable[str]) -> list[str]:
    """Clean an iterable of raw words into a sorted, deduplicated list."""
    raise NotImplementedError("wordlist.clean is not implemented yet")


def has_word(word: str, vocabulary: Collection[str]) -> bool:
    """Return True if cleaned `word` is in `vocabulary`."""
    raise NotImplementedError("wordlist.has_word is not implemented yet")
