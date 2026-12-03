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
    """Load and clean the accepted word list from a file path.

    Real I/O lives in :mod:`wordlist.loader`; this delegates here so that
    only ``interface.py`` is imported across folders.
    """
    from .loader import load_list as _load_list

    return _load_list(path)


def load_online_vocabulary(
    freq_url: str,
    dict_url: str,
    short_limit: int = 8000,
) -> frozenset[str]:
    """Build a clean vocabulary by intersecting a frequency list with a dictionary.

    3-letter words are restricted to the top `short_limit` frequency entries to
    exclude obscure 3-letter abbreviations, while 4-16 letter words use the full
    frequency list intersected with the dictionary.
    """
    from urllib.error import URLError

    from .loader import fetch_url_tokens

    try:
        tokens = fetch_url_tokens(freq_url)
        dict_words = frozenset(clean(fetch_url_tokens(dict_url)))
    except (URLError, OSError, ValueError) as exc:
        raise ValueError(f"Cannot load online vocabulary: {exc}") from exc

    # FrequencyFiles like en_50k.txt have "<word> <count>" pairs; keep alpha tokens in order.
    freq_words = [t for t in tokens if t.isalpha()]
    short_words = {w for w in clean(freq_words[:short_limit]) if len(w) == MIN_LENGTH}
    long_words = {w for w in clean(freq_words) if len(w) > MIN_LENGTH}
    return frozenset((short_words | long_words) & dict_words)


def clean(words: Iterable[str]) -> list[str]:
    """Clean an iterable of raw words into a sorted, deduplicated list.

    Pure logic: lowercase, strip non-letters (keep a-z only), length 3-16
    inclusive, deduplicate, sort. No filesystem access.
    """
    cleaned: set[str] = set()
    for raw in words:
        word = "".join(ch for ch in raw.lower() if "a" <= ch <= "z")
        if MIN_LENGTH <= len(word) <= MAX_LENGTH:
            cleaned.add(word)
    return sorted(cleaned)


def has_word(word: str, vocabulary: Collection[str]) -> bool:
    """Return True if cleaned `word` is in `vocabulary`.

    O(1) membership check when ``vocabulary`` is a set. ``word`` must already
    be cleaned (lowercase, letters only).
    """
    return word in vocabulary
