"""wordlist.loader — filesystem I/O for the word list. No business rules here."""

from __future__ import annotations

from .interface import clean, load_list


def load_list(path: str) -> list[str]:
    """Read a file, split on whitespace, and clean via wordlist.clean."""
    raise NotImplementedError("wordlist.loader.load_list is not implemented yet")
