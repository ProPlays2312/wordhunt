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


def _normalize_board(board: list[list[str]]) -> list[list[str]] | None:
    """Return a lowercased rectangular copy of `board`, or None if empty/jagged."""
    if not board or not isinstance(board, list) or not board[0]:
        return None
    cols = len(board[0])
    if any(not isinstance(row, list) or len(row) != cols for row in board):
        return None
    return [[str(cell).lower() for cell in row] for row in board]


def find_words(
    board: list[list[str]],
    trie: Trie,
    min_length: int = 3,
) -> list[dict]:
    """DFS from every cell, visited set per path with backtrack, trie prefix pruning.

    Returns list of {"word", "path", "score"} deduplicated by word string.
    """
    grid = _normalize_board(board)
    if grid is None:
        return []

    rows = len(grid)
    cols = len(grid[0])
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
            child = node.children.get(grid[nr][nc])
            if child is None:
                continue  # prune: current prefix is not in the trie
            visited[nr][nc] = True
            path.append((nr, nc))
            explore(nr, nc, child, path)
            path.pop()
            visited[nr][nc] = False

    for r in range(rows):
        for c in range(cols):
            child = trie.root.children.get(grid[r][c])
            if child is None:
                continue
            visited[r][c] = True
            explore(r, c, child, [(r, c)])
            visited[r][c] = False

    return list(found.values())


def is_traceable(word: str, board: list[list[str]], trie: Trie | None = None) -> bool:
    """Return True if word can be traced on board without reusing a cell."""
    if not word:
        return False
    grid = _normalize_board(board)
    if grid is None:
        return False

    target = word.lower()
    rows = len(grid)
    cols = len(grid[0])
    visited = [[False] * cols for _ in range(rows)]

    def explore(r: int, c: int, matched: int) -> bool:
        if matched == len(target):
            return True
        needed = target[matched]
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if visited[nr][nc] or grid[nr][nc] != needed:
                continue
            visited[nr][nc] = True
            if explore(nr, nc, matched + 1):
                return True
            visited[nr][nc] = False
        return False

    first = target[0]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != first:
                continue
            visited[r][c] = True
            if len(target) == 1 or explore(r, c, 1):
                return True
            visited[r][c] = False
    return False
