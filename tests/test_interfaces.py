"""tests/test_interfaces.py — one interface test per module.

These tests call only the public interface functions and must fail loudly
(NotImplementedError) until each module is implemented.
"""

from __future__ import annotations

import pytest

from generator.interface import generate_board, make_board, should_keep
from letters.interface import random_board, random_letter
from solver.interface import find_words, is_traceable
from wordlist.interface import clean, has_word, load_list


def test_wordlist_clean_rejects_bad_input():
    with pytest.raises(NotImplementedError):
        clean(["Cat", "dog!", "a", "123"])


def test_solver_find_words_not_implemented():
    board = [["A"] * 4 for _ in range(4)]
    with pytest.raises(NotImplementedError):
        find_words(board, {"AAA"})


def test_solver_is_traceable_not_implemented():
    board = [["A"] * 4 for _ in range(4)]
    with pytest.raises(NotImplementedError):
        is_traceable("AAA", board)


def test_generator_make_board_not_implemented():
    with pytest.raises(NotImplementedError):
        make_board()


def test_generator_generate_board_not_implemented():
    with pytest.raises(NotImplementedError):
        generate_board(10, 100, lambda b, v: [])


def test_letters_random_letter_not_implemented():
    with pytest.raises(NotImplementedError):
        random_letter()


def test_letters_random_board_not_implemented():
    with pytest.raises(NotImplementedError):
        random_board()
