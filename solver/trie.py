"""solver.trie — prefix tree for fast pruning during DFS. Pure data structure."""

from __future__ import annotations

from collections.abc import Collection


class TrieNode:
    __slots__ = ("children", "is_word", "word")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word: bool = False
        self.word: str | None = None  # original vocabulary word at terminal nodes


class Trie:
    """Prefix tree supporting insert, has_word, and has_prefix.

    Matching is case-insensitive (children are keyed by the lowered character)
    while the original casing of each inserted word is preserved at its
    terminal node, so results echo the vocabulary as supplied.
    """

    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        """Insert `word` into the trie."""
        node = self.root
        for ch in word:
            key = ch.lower()
            node = node.children.setdefault(key, TrieNode())
        node.is_word = True
        node.word = word

    def has_word(self, word: str) -> bool:
        """Return True if `word` was inserted (case-insensitive)."""
        node = self._find(word)
        return node is not None and node.is_word

    def has_prefix(self, prefix: str) -> bool:
        """Return True if any inserted word starts with `prefix` (case-insensitive)."""
        return self._find(prefix) is not None

    def _find(self, s: str) -> TrieNode | None:
        """Return the trie node reached by `s`, or None if no such prefix exists."""
        node = self.root
        for ch in s:
            node = node.children.get(ch.lower())
            if node is None:
                return None
        return node

    @classmethod
    def build(cls, vocabulary: Collection[str]) -> "Trie":
        """Build a Trie from a collection of words."""
        trie = cls()
        for word in vocabulary:
            if word:
                trie.insert(word)
        return trie
