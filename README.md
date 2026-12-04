# Word Hunt Solver and Board Generator

A 4x4 word-search helper with a Python backend (trie-based DFS solver + board generator)
and a vanilla HTML/CSS/JS frontend.

## Structure
- `brain/` — one orchestration function per flow (solve, generate, validate)
- `solver/` — trie + DFS with visited-set backtracking (no cell reuse)
- `generator/` — rejection-sampling board generator with vowel guard
- `letters/` — English-frequency-weighted letters
- `wordlist/` — cloud dictionary loader/cleaner (curated ENABLE word list)
- `static/` — frontend (HTML/CSS/JS, no framework)
- `api/index.py` — Vercel serverless entry point (re-exports the Flask `app`)
- `vercel.json` — Vercel build/route config
- `tests/` — one interface test per module

## Build order (walking skeleton first)
1. Console skeleton: hard-coded board → `find_words` → print results
2. `wordlist/` loader + cleaner against real ENABLE list
3. `generator/` board generation with attempt cap
4. `brain/` orchestration + Flask routes
5. `static/` frontend wiring
6. One interface test per module; error handling polish

## Run locally
```
pip install -r requirements.txt
python app.py
```
Then open `http://localhost:5000`.

The accepted word list is fetched from the cloud on first use (Norvig's curated ENABLE/Scrabble dictionary, ~172k real words) and cached in memory. Startup stays fast because nothing is downloaded at import time. A small built-in fallback is used if the network is unavailable.

## Deploy to Vercel
The Flask app is deployment-ready. `vercel.json` routes all requests to `api/index.py`, which re-exports the `app` object for Vercel's Python runtime.

```
npm i -g vercel
vercel        # preview deploy
vercel --prod # production deploy
```
Or import `https://github.com/ProPlays2312/wordhunt` in the Vercel dashboard and deploy — no config needed.

All files (word list, frontend, modules) are bundled automatically. The app runs the same code locally and on Vercel.
