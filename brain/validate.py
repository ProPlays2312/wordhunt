"""brain.validate — orchestration for Flow 3: Play and validate a word.

One function per flow. Returns accepted or a specific failure reason.
"""

from __future__ import annotations

from solver.interface import is_traceable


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
    """
    raise NotImplementedError("brain.validate.validate_word is not implemented yet")
