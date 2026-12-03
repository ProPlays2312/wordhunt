"""generator module — hides board quality policy and the retry loop.

Public interface (contract):
    make_board() -> list[list[str]]
        Build a single 4x4 board using frequency-weighted letters with a vowel guard.
        Use letters.weights.random_board().

    should_keep(board: list[list[str]], find_words, target_min_words: int) -> bool
        Solve the board and return True if it contains at least target_min_words valid words.

    generate_board(target_min_words: int, max_attempts: int) -> list[list[str]] | None
        Rejection sampling: loop make_board -> solve -> should_keep until the target
        is met or max_attempts is exceeded. Returns None if the target cannot be reached.

Only interface.py is imported across folders.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from letters.weights import random_board
from wordlist.interface import load_online_vocabulary

# Default vocabulary, fetched from online word lists.
# Falls back to an empty frozenset if offline so the module stays importable;
# callers can bind find_words to their own vocabulary for deterministic tests.
_ONLINE_FREQ_URL = (
    "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/"
    "content/2018/en/en_50k.txt"
)
_ONLINE_DICT_URL = "https://norvig.com/ngrams/enable1.txt"

try:
    DEFAULT_VOCABULARY: frozenset[str] = load_online_vocabulary(
        _ONLINE_FREQ_URL, _ONLINE_DICT_URL
    )
except ValueError:
    DEFAULT_VOCABULARY = frozenset()


def make_board() -> list[list[str]]:
    """Build one 4x4 board with weighted letters and a vowel guard (3-7 vowels)."""
    return random_board()


def should_keep(
    board: list[list[str]],
    find_words: Callable[[list[list[str]], object], list[dict]],
    target_min_words: int,
) -> bool:
    """Return True if board yields at least target_min_words valid words."""
    found = find_words(board, DEFAULT_VOCABULARY)
    return len(found) >= target_min_words


def generate_board(
    target_min_words: int,
    max_attempts: int,
    find_words: Callable[[list[list[str]], object], list[dict]],
) -> list[list[str]] | None:
    """Generate boards until one meets the word-count target or attempts are exhausted."""
    for _ in range(max_attempts):
        board = make_board()
        if should_keep(board, find_words, target_min_words):
            return board
    return None
