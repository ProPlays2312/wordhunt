"""generator.board — 4x4 grid representation. Pure data, no business rules."""

from __future__ import annotations

BOARD_SIZE: int = 4


def empty_board() -> list[list[str]]:
    """Return a 4x4 grid filled with placeholder dots."""
    return [["." for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def is_valid_cell(row: int, col: int) -> bool:
    """Return True if (row, col) is inside the 4x4 grid."""
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE
