"""generator.board — 4x4 grid representation. Pure data, no business rules."""

from __future__ import annotations

BOARD_SIZE: int = 4


def empty_board() -> list[list[str]]:
    """Return a 4x4 grid filled with placeholder dots."""
    raise NotImplementedError("generator.board.empty_board is not implemented yet")


def is_valid_cell(row: int, col: int) -> bool:
    """Return True if (row, col) is inside the 4x4 grid."""
    raise NotImplementedError("generator.board.is_valid_cell is not implemented yet")
