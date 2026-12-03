# Word Hunt Solver and Board Generator

A 4x4 word-search helper with a Python backend (trie-based DFS solver + board generator)
and a vanilla HTML/CSS/JS frontend.

## Structure
- `brain/` — one orchestration function per flow (solve, generate, validate)
- `solver/` — trie + DFS with visited-set backtracking (no cell reuse)
- `generator/` — rejection-sampling board generator with vowel guard
- `letters/` — English-frequency-weighted letters
- `wordlist/` — ENABLE loader/cleaner
- `static/` — frontend (HTML/CSS/JS, no framework)
- `tests/` — one interface test per module

## Build order (walking skeleton first)
1. Console skeleton: hard-coded board → `find_words` → print results
2. `wordlist/` loader + cleaner against real ENABLE list
3. `generator/` board generation with attempt cap
4. `brain/` orchestration + Flask routes
5. `static/` frontend wiring
6. One interface test per module; error handling polish

## Run
```
pip install -r requirements.txt
python app.py
```
Then open `http://localhost:5000`.
