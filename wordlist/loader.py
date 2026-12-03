"""wordlist.loader — filesystem I/O for the word list. No business rules here."""

from __future__ import annotations

from .interface import clean, load_list


def load_list(path: str) -> list[str]:
    """Read a file, split on whitespace, and clean via wordlist.clean.

    Raises FileNotFoundError if the file does not exist, and ValueError on
    bad input (e.g. unreadable/empty file).
    """
    if not isinstance(path, str) or not path:
        raise ValueError("wordlist.load_list requires a non-empty path")

    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except FileNotFoundError:
        raise
    except OSError as exc:
        raise ValueError(f"Cannot read word list at {path!r}: {exc}") from exc

    if not text:
        raise ValueError(f"Word list is empty: {path!r}")

    return clean(text.split())
