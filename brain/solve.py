"""brain.solve — orchestration for Flow 1: Solve a board.

One function per flow. No SQL, no HTTP details, no vendor SDK calls.
"""

from __future__ import annotations

from solver.interface import find_words


def solve(board: list[list[str]], vocabulary) -> list[dict]:
    """Run the solver on a board and return found words with paths and scores.

    Entry point for Flow 1. Delegates to solver.find_words.
    """
    raise NotImplementedError("brain.solve.solve is not implemented yet")
