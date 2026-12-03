"""brain.validate — orchestration for Flow 3: Play and validate a word.

One function per flow. Returns accepted or a specific failure reason.
"""

from __future__ import annotations

from solver.interface import is_traceable
from wordlist.interface import has_word

MIN_LENGTH: int = 3


def _clean(word: str) -> str:
    """Lowercase and keep letters only, mirroring wordlist.clean."""
    return "".join(ch for ch in word.lower() if "a" <= ch <= "z")


def validate_word(
    candidate: str,
    board: list[list[str]],
    found: set[str],
    vocabulary,
) -> tuple[bool, str | None]:
    """Validate a player-submitted word.

    Returns (accepted: bool, failure_reason: str | None).
    Specific failure reasons: "too_short", "not_in_dictionary",
    "untraceable", "already_found".

    Checks run in priority order: too_short -> not_in_dictionary ->
    untraceable -> already_found.
    """
    cleaned = _clean(candidate)

    if len(cleaned) < MIN_LENGTH:
        return False, "too_short"

    if not has_word(cleaned, vocabulary):
        return False, "not_in_dictionary"

    if not is_traceable(cleaned, board):
        return False, "untraceable"

    if cleaned in found:
        return False, "already_found"

    return True, None
