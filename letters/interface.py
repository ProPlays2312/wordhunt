"""letters module — hides letter distribution and vowel policy.

Public interface (contract):
    random_letter() -> str
        Return a single uppercase letter drawn from English-frequency weights.

    random_board() -> list[list[str]]
        Return a 4x4 board of random letters with a vowel guard (3 to 7 vowels).

Only interface.py is imported across folders.
"""

from __future__ import annotations

from letters.weights import random_board, random_letter

__all__ = ["random_board", "random_letter"]
