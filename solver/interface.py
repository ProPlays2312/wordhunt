"""solver module — hides the search algorithm and data structure.

Public interface (contract):
    find_words(board: list[list[str]], vocabulary: Collection[str]) -> list[dict]
        Return every valid word (length >= MIN_LENGTH) traceable on the 4x4 board
        by moving to any of the 8 neighbouring cells without reusing a cell,
        scored by word length. Each entry: {"word": str, "path": list[tuple[int,int]], "score": int}.
        Words are deduplicated by word string (same word via multiple paths counts once).

    is_traceable(word: str, board: list[list[str]]) -> bool
        Return True if `word` can be traced on `board` under the same rules.

Only interface.py is imported across folders. Nothing imports trie.py / dfs.py internals.
"""

from __future__ import annotations

from collections.abc import Collection
from functools import lru_cache

from .dfs import find_words as dfs_find_words
from .dfs import is_traceable as dfs_is_traceable
from .trie import Trie

MIN_LENGTH: int = 3


@lru_cache(maxsize=2)
def _build_cached_trie(vocabulary: frozenset[str]) -> Trie:
    """Cache the Trie for immutable frozenset vocabularies."""
    return Trie.build(vocabulary)


def find_words(
    board: list[list[str]],
    vocabulary: Collection[str],
) -> list[dict]:
    """Find all valid traceable words on the board. Deduplicated by word string."""
    trie = (
        _build_cached_trie(vocabulary)
        if isinstance(vocabulary, frozenset)
        else Trie.build(vocabulary)
    )
    return dfs_find_words(board, trie, MIN_LENGTH)


def is_traceable(word: str, board: list[list[str]]) -> bool:
    """Return True if word can be traced on the board without reusing a cell."""
    trie = Trie.build([word])
    return dfs_is_traceable(word, board, trie)
