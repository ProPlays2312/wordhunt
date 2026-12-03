"""app.py — entry layer: Flask app, DOM-adjacent wiring, no business rules.

Routes parse/validate input, call exactly one brain function, shape output.
No framework types are passed down into brain/ or modules.
"""

from __future__ import annotations

from flask import Flask, jsonify, request

from brain.generate import generate_board as bg_generate_board
from brain.solve import solve as bs_solve
from brain.validate import validate_word as bv_validate_word
from wordlist.interface import load_list

app = Flask(__name__)

VOCABULARY: list[str] = []


@app.route("/")
def index():
    raise NotImplementedError("app.index is not implemented yet")


@app.route("/api/solve", methods=["POST"])
def api_solve():
    raise NotImplementedError("app.api_solve is not implemented yet")


@app.route("/api/generate", methods=["POST"])
def api_generate():
    raise NotImplementedError("app.api_generate is not implemented yet")


@app.route("/api/validate", methods=["POST"])
def api_validate():
    raise NotImplementedError("app.api_validate is not implemented yet")


if __name__ == "__main__":
    app.run(debug=True)
