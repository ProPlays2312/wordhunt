"""tests/test_app.py — integration tests for the Flask API and frontend wiring."""

from __future__ import annotations

import pathlib

import app as app_module
import generator.interface as gen_iface
from app import app


def test_index_serves_html():
    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert b"Word Hunt" in res.data
    assert b'id="timer"' in res.data
    assert b'id="best-score"' in res.data
    assert b'id="toggle-timer"' in res.data


def test_api_generate_and_solve_and_validate(monkeypatch):
    # Patch the lazy cloud loaders so the test is deterministic and offline.
    sample = frozenset(
        {"cat", "cats", "act", "acts", "rat", "rats", "art", "arts", "tar", "star", "cart", "scar"}
    )
    monkeypatch.setattr(app_module, "vocabulary", lambda: sample)
    monkeypatch.setattr(gen_iface, "default_vocabulary", lambda: sample)
    monkeypatch.setattr(
        gen_iface,
        "make_board",
        lambda: [
            ["C", "A", "T", "S"],
            ["R", "A", "T", "S"],
            ["S", "T", "A", "R"],
            ["X", "X", "X", "X"],
        ],
    )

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
    assert client.post("/api/solve", json={"board": [["A"], ["B", "C"]]}).status_code == 400
    assert client.post("/api/solve", json={"board": "bad"}).status_code == 400
    assert client.post("/api/generate", json={}).status_code == 400
    assert client.post("/api/generate", json={"target_min_words": "x", "max_attempts": 1}).status_code == 400
    assert client.post("/api/validate", json={}).status_code == 400
    assert client.post("/api/validate", json={"candidate": "cat", "board": [[1, 2]]}).status_code == 400


def test_frontend_js_uses_valid_api_paths():
    js_path = pathlib.Path(__file__).resolve().parent.parent / "static" / "app.js"
    js = js_path.read_text(encoding="utf-8")
    assert 'apiPost("/api/' not in js
    assert 'apiPost("/generate"' in js
    assert 'apiPost("/validate"' in js
    assert 'apiPost("/solve"' in js


def test_wordlist_load_list_from_url(monkeypatch):
    import io
    from wordlist.interface import load_list

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(
        "wordlist.loader.urlopen",
        lambda url, timeout=8: FakeResp(b"Cat dog! a 123 QUICK\n"),
    )
    assert load_list("https://example.com/words.txt") == ["cat", "dog", "quick"]


def test_vercel_entrypoint_and_config():
    import json
    from api.index import app as vercel_app

    assert vercel_app is app
    root = pathlib.Path(__file__).resolve().parent.parent
    cfg = json.loads((root / "vercel.json").read_text(encoding="utf-8"))
    assert cfg["rewrites"] == [{"source": "/(.*)", "destination": "/api/index"}]
