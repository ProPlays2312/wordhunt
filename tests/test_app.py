"""tests/test_app.py — integration tests for the Flask API and frontend wiring."""

from __future__ import annotations

import pathlib

from app import app


def test_index_serves_html():
    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert b"Word Hunt" in res.data


def test_api_generate_and_solve_and_validate():
    client = app.test_client()

    gen = client.post("/api/generate", json={"target_min_words": 8, "max_attempts": 50})
    assert gen.status_code == 200
    board = gen.get_json()["board"]
    assert len(board) == 4 and all(len(row) == 4 for row in board)

    solved = client.post("/api/solve", json={"board": board})
    assert solved.status_code == 200
    words = solved.get_json()["words"]
    assert len(words) >= 8

    valid_word = words[0]["word"]
    v1 = client.post(
        "/api/validate",
        json={"candidate": valid_word, "board": board, "found": []},
    )
    assert v1.status_code == 200
    assert v1.get_json() == {"accepted": True, "reason": None}

    v_dup = client.post(
        "/api/validate",
        json={"candidate": valid_word, "board": board, "found": [valid_word]},
    )
    assert v_dup.status_code == 200
    assert v_dup.get_json() == {"accepted": False, "reason": "already_found"}

    v_short = client.post(
        "/api/validate",
        json={"candidate": "hi", "board": board, "found": []},
    )
    assert v_short.status_code == 200
    assert v_short.get_json() == {"accepted": False, "reason": "too_short"}


def test_api_error_handling():
    client = app.test_client()
    assert client.post("/api/solve", json={}).status_code == 400
    assert client.post("/api/generate", json={}).status_code == 400
    assert client.post("/api/generate", json={"target_min_words": "x", "max_attempts": 1}).status_code == 400
    assert client.post("/api/validate", json={}).status_code == 400


def test_frontend_js_uses_valid_api_paths():
    js_path = pathlib.Path(__file__).resolve().parent.parent / "static" / "app.js"
    js = js_path.read_text(encoding="utf-8")
    assert 'apiPost("/api/' not in js
    assert 'apiPost("/generate"' in js
    assert 'apiPost("/validate"' in js
    assert 'apiPost("/solve"' in js
