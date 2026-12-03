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

MIN_LENGTH: int = 3


def find_words(
    board: list[list[str]],
    vocabulary: Collection[str],
) -> list[dict]:
    """Find all valid traceable words on the board. Deduplicated by word string."""
    raise NotImplementedError("solver.find_words is not implemented yet")


def is_traceable(word: str, board: list[list[str]]) -> bool:
    """Return True if word can be traced on the board without reusing a cell."""
    raise NotImplementedError("solver.is_traceable is not implemented yet")
