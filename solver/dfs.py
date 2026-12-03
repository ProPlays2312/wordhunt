"""solver.dfs — depth-first search over the board with visited-set backtracking.

Pure logic: no I/O, no framework types. Hides the decision of how paths are explored.
"""

from __future__ import annotations

from collections.abc import Collection

from .trie import Trie, TrieNode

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
    if not board or not board[0]:
        return []

    rows = len(board)
    cols = len(board[0])
    found: dict[str, dict] = {}
    visited = [[False] * cols for _ in range(rows)]

    def explore(
        r: int,
        c: int,
        node: TrieNode,
        path: list[tuple[int, int]],
    ) -> None:
        if node.is_word and len(path) >= min_length and node.word not in found:
            found[node.word] = {
                "word": node.word,
                "path": list(path),
                "score": len(node.word),
            }

        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue  # no wrap-around across edges
            if visited[nr][nc]:
                continue  # never reuse a cell
            child = node.children.get(board[nr][nc].lower())
            if child is None:
                continue  # prune: current prefix is not in the trie
            visited[nr][nc] = True
            path.append((nr, nc))
            explore(nr, nc, child, path)
            path.pop()
            visited[nr][nc] = False

    for r in range(rows):
        for c in range(cols):
            child = trie.root.children.get(board[r][c].lower())
            if child is None:
                continue
            visited[r][c] = True
            explore(r, c, child, [(r, c)])
            visited[r][c] = False

    return list(found.values())


def is_traceable(word: str, board: list[list[str]], trie: Trie) -> bool:
    """Return True if word can be traced on board without reusing a cell."""
    if not word:
        return False
    if not board or not board[0]:
        return False

    rows = len(board)
    cols = len(board[0])
    visited = [[False] * cols for _ in range(rows)]

    def explore(r: int, c: int, node: TrieNode, matched: int) -> bool:
        """`matched` characters of `word` are consumed; `node` is word[:matched]."""
        if matched == len(word):
            return True
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if visited[nr][nc]:
                continue
            child = node.children.get(board[nr][nc].lower())
            if child is None:
                continue
            visited[nr][nc] = True
            if explore(nr, nc, child, matched + 1):
                return True
            visited[nr][nc] = False
        return False

    first = word[0].lower()
    for r in range(rows):
        for c in range(cols):
            if board[r][c].lower() != first:
                continue
            child = trie.root.children.get(board[r][c].lower())
            if child is None:
                continue
            visited[r][c] = True
            if len(word) == 1 or explore(r, c, child, 1):
                return True
            visited[r][c] = False
    return False
