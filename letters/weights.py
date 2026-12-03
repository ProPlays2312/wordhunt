"""letters.weights — English letter-frequency table and vowel guard. Pure data."""

from __future__ import annotations

VOWELS: frozenset[str] = frozenset("AEIOU")
# Q is excluded to avoid the Qu tile complexity.
CONSONANTS: frozenset[str] = frozenset("BCDFGHJKLMNPQRSTVWXYZ")


def random_letter() -> str:
    """Return one uppercase letter drawn from English-frequency weights."""
    raise NotImplementedError("letters.weights.random_letter is not implemented yet")


def random_board() -> list[list[str]]:
    """Return a 4x4 board with 3 to 7 vowels, rest weighted consonants."""
    raise NotImplementedError("letters.weights.random_board is not implemented yet")
