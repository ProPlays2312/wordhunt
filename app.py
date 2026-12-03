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
from wordlist.interface import load_list

app = Flask(__name__)

VOCABULARY: list[str] = []

WORDLIST_PATH = os.path.join(os.path.dirname(__file__), "wordlist", "enable.txt")
try:
    VOCABULARY = load_list(WORDLIST_PATH)
except (FileNotFoundError, ValueError):
    VOCABULARY = []
    print(
        f"Warning: could not load word list from {WORDLIST_PATH!r}; "
        "starting with an empty vocabulary."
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


@app.route("/api/solve", methods=["POST"])
def api_solve():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    if board is None:
        return jsonify({"error": "missing board"}), 400
    words = bs_solve(board, VOCABULARY)
    return jsonify({"words": words})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    target_min_words = data.get("target_min_words")
    max_attempts = data.get("max_attempts")
    if target_min_words is None or max_attempts is None:
        return jsonify({"error": "missing target_min_words or max_attempts"}), 400
    board = bg_generate_board(int(target_min_words), int(max_attempts), bs_solve)
    if board is None:
        return jsonify({"error": "target unreachable"})
    return jsonify({"board": board})


@app.route("/api/validate", methods=["POST"])
def api_validate():
    data = request.get_json(silent=True) or {}
    candidate = data.get("candidate")
    board = data.get("board")
    found = data.get("found", [])
    if candidate is None or board is None:
        return jsonify({"error": "missing candidate or board"}), 400
    accepted, reason = bv_validate_word(candidate, board, set(found), VOCABULARY)
    return jsonify({"accepted": accepted, "reason": reason})


if __name__ == "__main__":
    app.run(debug=True)
