"""brain.generate — orchestration for Flow 2: Generate a playable board.

One function per flow. No SQL, no HTTP details, no vendor SDK calls.
"""

from __future__ import annotations

from generator.interface import generate_board as _generate_board


def generate_board(target_min_words: int, max_attempts: int, find_words) -> list[list[str]] | None:
    """Generate boards until one meets the word-count target or attempts are exhausted.

    Entry point for Flow 2. Delegates to generator.generate_board.
    """
    return _generate_board(target_min_words, max_attempts, find_words)
