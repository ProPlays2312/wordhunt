"""solver.trie — prefix tree for fast pruning during DFS. Pure data structure."""

from __future__ import annotations

from collections.abc import Collection


class TrieNode:
    __slots__ = ("children", "is_word")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word: bool = False


class Trie:
    """Prefix tree supporting insert, has_word, and has_prefix."""

    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        raise NotImplementedError("Trie.insert is not implemented yet")

    def has_word(self, word: str) -> bool:
        raise NotImplementedError("Trie.has_word is not implemented yet")

    def has_prefix(self, prefix: str) -> bool:
        raise NotImplementedError("Trie.has_prefix is not implemented yet")

    @classmethod
    def build(cls, vocabulary: Collection[str]) -> "Trie":
        """Build a Trie from a collection of words."""
        raise NotImplementedError("Trie.build is not implemented yet")
