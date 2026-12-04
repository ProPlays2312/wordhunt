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
from functools import lru_cache
from typing import Final

MIN_LENGTH: Final[int] = 3
MAX_LENGTH: Final[int] = 16

# Curated ENABLE/Scrabble dictionary (real words only, public domain).
# Fetched from the cloud on first use and cached for the lifetime of the process.
DICT_URL: Final[str] = "https://norvig.com/ngrams/enable1.txt"

# Used only if the cloud fetch fails, so the game never starts empty.
_FALLBACK_WORDS: Final[tuple[str, ...]] = (
    "cat dog sun run sit love word game board tile find play score best time "
    "the and you are for not with this that have from they want word hunt "
    "apple banana orange grape lemon peach berry fruit tree river mountain "
    "house car train plane ship road street city town village farm water "
    "fire wind earth night day morning evening star moon sky cloud rain snow "
    "happy sad fast slow big small good bad new old hot cold red blue green "
    "black white young strong quiet loud near far high low left right open "
    "close walk talk read write eat drink sleep wake work rest friend family "
    "music song dance book page pen paper desk chair table door window room "
    "school teacher student learn teach know think ask answer help give take "
    "make build create start stop finish next last first never always often "
    "search solve spell letter path neighbor wordlist question answer"
)


@lru_cache(maxsize=1)
def get_vocabulary(url: str = DICT_URL, timeout: int = 8) -> frozenset[str]:
    """Return the cleaned cloud vocabulary, fetched once and cached.

    Uses a curated Scrabble dictionary so every accepted word is a real word.
    Falls back to a small built-in set if the network is unavailable.
    """
    from urllib.error import URLError

    from .loader import fetch_url_tokens

    try:
        words = clean(fetch_url_tokens(url, timeout=timeout))
    except (URLError, OSError, ValueError):
        return frozenset(_FALLBACK_WORDS)
    return frozenset(words)


def load_list(path: str) -> list[str]:
    """Load and clean the accepted word list from a file path.

    Real I/O lives in :mod:`wordlist.loader`; this delegates here so that
    only ``interface.py`` is imported across folders.
    """
    from .loader import load_list as _load_list

    return _load_list(path)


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
