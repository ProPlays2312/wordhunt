"""letters.weights — English letter-frequency table and vowel guard. Pure data."""

from __future__ import annotations

import random

VOWELS: frozenset[str] = frozenset("AEIOU")
# Q is excluded to avoid the Qu tile complexity.
_ALPHABET: frozenset[str] = frozenset("ABCDEFGHIJKLMNOPRSTUVWXYZ")  # A-Z without Q
CONSONANTS: frozenset[str] = _ALPHABET - VOWELS

# Relative English letter frequencies (scaled x100, integers).
# Q is omitted entirely so it can never be drawn.
_FREQUENCY: dict[str, int] = {
    "E": 1270,
    "T": 910,
    "A": 820,
    "O": 750,
    "I": 700,
    "N": 670,
    "S": 630,
    "H": 610,
    "R": 600,
    "D": 430,
    "L": 400,
    "C": 280,
    "U": 280,
    "M": 240,
    "W": 240,
    "F": 220,
    "G": 200,
    "Y": 200,
    "P": 190,
    "B": 150,
    "V": 100,
    "K": 80,
    "J": 20,
    "X": 20,
    "Z": 10,
}

_BOARD_SIZE = 4
_MIN_VOWELS = 3
_MAX_VOWELS = 7


def random_letter() -> str:
    """Return one uppercase letter drawn from English-frequency weights."""
    letters = list(_FREQUENCY)
    weights = [_FREQUENCY[ch] for ch in letters]
    return random.choices(letters, weights=weights, k=1)[0]


def random_board() -> list[list[str]]:
    """Return a 4x4 board with 3 to 7 vowels, rest weighted consonants."""
    total = _BOARD_SIZE * _BOARD_SIZE
    vowel_count = random.randint(_MIN_VOWELS, _MAX_VOWELS)

    vowel_letters = sorted(VOWELS)
    vowel_weights = [_FREQUENCY[ch] for ch in vowel_letters]
    cells = random.choices(vowel_letters, weights=vowel_weights, k=vowel_count)

    consonant_letters = sorted(CONSONANTS)
    consonant_weights = [_FREQUENCY[ch] for ch in consonant_letters]
    cells += random.choices(
        consonant_letters, weights=consonant_weights, k=total - vowel_count
    )

    random.shuffle(cells)

    return [
        cells[r * _BOARD_SIZE : (r + 1) * _BOARD_SIZE]
        for r in range(_BOARD_SIZE)
    ]
