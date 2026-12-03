"""solver.dfs — depth-first search over the board with visited-set backtracking.

Pure logic: no I/O, no framework types. Hides the decision of how paths are explored.
"""

from __future__ import annotations

from collections.abc import Collection

from .trie import Trie

DIRECTIONS: list[tuple[int, int]] = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]


def find_words(
    board: list[list[str]],
    trie: Trie,
    min_length: int = 3,
) -> list[dict]:
    """DFS from every cell, visited set per path with backtrack, trie prefix pruning.

    Returns list of {"word", "path", "score"} deduplicated by word string.
    """
    raise NotImplementedError("dfs.find_words is not implemented yet")


def is_traceable(word: str, board: list[list[str]], trie: Trie) -> bool:
    """Return True if word can be traced on board without reusing a cell."""
    raise NotImplementedError("dfs.is_traceable is not implemented yet")
