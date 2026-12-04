"""wordlist.loader — filesystem I/O for the word list. No business rules here."""

from __future__ import annotations

from functools import lru_cache
from urllib.error import URLError
from urllib.request import urlopen

from .interface import clean, load_list


@lru_cache(maxsize=4)
def fetch_url_tokens(url: str, timeout: int = 8) -> tuple[str, ...]:
    """Fetch a remote word list once per URL, preserving token order."""
    with urlopen(url, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="replace")
    if not text:
        raise ValueError(f"Word list is empty: {url!r}")
    return tuple(text.split())


def load_list(path: str) -> list[str]:
    """Read a file or HTTP(S) URL, split on whitespace, and clean via wordlist.clean.

    Raises FileNotFoundError if a local file does not exist, and ValueError on
    bad input (e.g. unreadable/empty file or failed URL fetch).
    """
    if not isinstance(path, str) or not path:
        raise ValueError("wordlist.load_list requires a non-empty path or URL")

    if path.startswith(("http://", "https://")):
        try:
            return clean(fetch_url_tokens(path))
        except (URLError, OSError, ValueError) as exc:
            raise ValueError(f"Cannot fetch word list from {path!r}: {exc}") from exc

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
