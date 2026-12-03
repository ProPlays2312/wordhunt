"""app.py — entry layer: Flask app, DOM-adjacent wiring, no business rules.

Routes parse/validate input, call exactly one brain function, shape output.
No framework types are passed down into brain/ or modules.
"""

from __future__ import annotations

import os
from flask import Flask, jsonify, request, send_from_directory

from brain.generate import generate_board as bg_generate_board
from brain.solve import solve as bs_solve
from brain.validate import validate_word as bv_validate_word
from wordlist.interface import load_online_vocabulary

app = Flask(__name__)

ONLINE_FREQ_URL = (
    "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/"
    "content/2018/en/en_50k.txt"
)
ONLINE_DICT_URL = "https://norvig.com/ngrams/enable1.txt"

try:
    VOCABULARY: frozenset[str] = load_online_vocabulary(
        ONLINE_FREQ_URL, ONLINE_DICT_URL
    )
except ValueError:
    VOCABULARY = frozenset()
    print(
        f"Warning: could not fetch word lists from {ONLINE_FREQ_URL!r} / "
        f"{ONLINE_DICT_URL!r}; starting with an empty vocabulary."
    )


@app.after_request
def no_cache(response):
    """Stop browsers from caching HTML/JS/CSS so you always see the latest code."""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.route("/")
def index():
    """Serve the frontend; fall back to a JSON status if the file is absent."""
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return send_from_directory(static_dir, "index.html")
    return jsonify({"status": "ok", "message": "Word Hunt API"})


def _is_valid_board(board: object) -> bool:
    """Return True if `board` is a non-empty rectangular 2D list of strings."""
    if not isinstance(board, list) or not board or not isinstance(board[0], list) or not board[0]:
        return False
    cols = len(board[0])
    return all(
        isinstance(row, list) and len(row) == cols and all(isinstance(cell, str) for cell in row)
        for row in board
    )


@app.route("/api/solve", methods=["POST"])
def api_solve():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    if not _is_valid_board(board):
        return jsonify({"error": "invalid or missing board"}), 400
    words = bs_solve(board, VOCABULARY)
    return jsonify({"words": words})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    target_min_words = data.get("target_min_words")
    max_attempts = data.get("max_attempts")
    if target_min_words is None or max_attempts is None:
        return jsonify({"error": "missing target_min_words or max_attempts"}), 400
    try:
        target = int(target_min_words)
        attempts = int(max_attempts)
    except (TypeError, ValueError):
        return jsonify({"error": "target_min_words and max_attempts must be integers"}), 400
    if target < 0 or attempts <= 0:
        return jsonify({"error": "invalid target_min_words or max_attempts"}), 400
    board = bg_generate_board(target, attempts, bs_solve)
    if board is None:
        return jsonify({"error": "target unreachable"})
    return jsonify({"board": board})


@app.route("/api/validate", methods=["POST"])
def api_validate():
    data = request.get_json(silent=True) or {}
    candidate = data.get("candidate")
    board = data.get("board")
    found = data.get("found") or []
    if not isinstance(candidate, str) or not _is_valid_board(board) or not isinstance(found, list):
        return jsonify({"error": "invalid or missing candidate, board, or found"}), 400
    found_lower = {w.lower() for w in found}
    accepted, reason = bv_validate_word(candidate, board, found_lower, VOCABULARY)
    return jsonify({"accepted": accepted, "reason": reason})


if __name__ == "__main__":
    app.run(debug=True)
