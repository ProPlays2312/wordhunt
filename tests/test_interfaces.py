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


def test_wordlist_clean():
    assert clean(["Cat", "dog!", "a", "123", "QUICK"]) == ["cat", "dog", "quick"]


def test_wordlist_has_word():
    assert has_word("cat", {"cat", "dog", "quick"}) is True
    assert has_word("fox", {"cat", "dog", "quick"}) is False


def test_wordlist_load_list(tmp_path):
    p = tmp_path / "words.txt"
    p.write_text("Cat dog! a 123 QUICK\nfoo bar\n")
    assert load_list(str(p)) == ["bar", "cat", "dog", "foo", "quick"]


def test_wordlist_load_list_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_list(str(tmp_path / "nope.txt"))


def test_solver_find_words_returns_traced_words():
    board = [
        ["C", "A", "X", "X"],
        ["X", "T", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    result = find_words(board, {"CAT"})
    assert result == [
        {"word": "CAT", "path": [(0, 0), (0, 1), (1, 1)], "score": 3}
    ]


def test_solver_find_words_excludes_short_words():
    board = [
        ["C", "A", "X", "X"],
        ["X", "T", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    result = find_words(board, {"AT", "CAT"})
    assert result == [
        {"word": "CAT", "path": [(0, 0), (0, 1), (1, 1)], "score": 3}
    ]


def test_solver_find_words_deduplicates_by_word():
    board = [
        ["A", "A", "X", "X"],
        ["A", "A", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    result = find_words(board, {"AAA"})
    assert len(result) == 1
    assert result[0]["word"] == "AAA"
    assert result[0]["score"] == 3
    assert len(result[0]["path"]) == 3


def test_solver_find_words_rejects_cell_reuse():
    board = [
        ["A", "A", "X", "X"],
        ["A", "X", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    result = find_words(board, {"AAAA"})
    assert result == []


def test_solver_is_traceable_true_and_false():
    board = [
        ["C", "A", "X", "X"],
        ["X", "T", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    assert is_traceable("CAT", board) is True
    # "CTA" is traceable via (0,0)->(1,1)->(0,1); diagonal moves are allowed
    assert is_traceable("CTA", board) is True
    assert is_traceable("CAR", board) is False  # no "R" on the board


def test_solver_is_traceable_rejects_cell_reuse():
    single_a = [
        ["A", "X", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    # "AA" would require reusing the single "A" cell
    assert is_traceable("AA", single_a) is False


def test_solver_is_traceable_rejects_wrap_around():
    edges = [
        ["B", "X", "X", "A"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
        ["X", "X", "X", "X"],
    ]
    # "BA" is only reachable by wrapping across the horizontal edge, not allowed
    assert is_traceable("BA", edges) is False


def test_generator_make_board_not_implemented():
    with pytest.raises(NotImplementedError):
        make_board()


def test_generator_generate_board_not_implemented():
    with pytest.raises(NotImplementedError):
        generate_board(10, 100, lambda b, v: [])


def test_letters_random_letter_returns_valid_weighted_letter():
    letter = random_letter()
    assert isinstance(letter, str) and len(letter) == 1
    assert letter.isupper() and letter.isalpha()
    assert letter != "Q"


def test_letters_random_board_shape_and_vowel_guard():
    board = random_board()
    assert len(board) == 4
    assert all(len(row) == 4 for row in board)
    vowel_count = sum(cell in "AEIOU" for row in board for cell in row)
    assert 3 <= vowel_count <= 7
    assert all(cell != "Q" for row in board for cell in row)
