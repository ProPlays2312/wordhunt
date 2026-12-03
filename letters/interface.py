"""letters module — hides letter distribution and vowel policy.

Public interface (contract):
    random_letter() -> str
        Return a single uppercase letter drawn from English-frequency weights.

    random_board() -> list[list[str]]
        Return a 4x4 board of random letters with a vowel guard (3 to 7 vowels).

Only interface.py is imported across folders.
"""

from __future__ import annotations


def random_letter() -> str:
    """Return one uppercase letter drawn from English-frequency weights."""
    raise NotImplementedError("letters.random_letter is not implemented yet")


def random_board() -> list[list[str]]:
    """Return a 4x4 board with 3 to 7 vowels, rest weighted consonants."""
    raise NotImplementedError("letters.random_board is not implemented yet")
