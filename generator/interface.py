"""generator module — hides board quality policy and the retry loop.

Public interface (contract):
    make_board() -> list[list[str]]
        Build a single 4x4 board using frequency-weighted letters with a vowel guard.

    should_keep(board: list[list[str]], find_words, target_min_words: int) -> bool
        Solve the board and return True if it contains at least target_min_words valid words.

    generate_board(target_min_words: int, max_attempts: int) -> list[list[str]] | None
        Rejection sampling: loop make_board -> solve -> should_keep until the target
        is met or max_attempts is exceeded. Returns None if the target cannot be reached.

Only interface.py is imported across folders.
"""

from __future__ import annotations

from collections.abc import Callable


def make_board() -> list[list[str]]:
    """Build one 4x4 board with weighted letters and a vowel guard (3-7 vowels)."""
    raise NotImplementedError("generator.make_board is not implemented yet")


def should_keep(
    board: list[list[str]],
    find_words: Callable[[list[list[str]], object], list[dict]],
    target_min_words: int,
) -> bool:
    """Return True if board yields at least target_min_words valid words."""
    raise NotImplementedError("generator.should_keep is not implemented yet")


def generate_board(
    target_min_words: int,
    max_attempts: int,
    find_words: Callable[[list[list[str]], object], list[dict]],
) -> list[list[str]] | None:
    """Generate boards until one meets the word-count target or attempts are exhausted."""
    raise NotImplementedError("generator.generate_board is not implemented yet")
