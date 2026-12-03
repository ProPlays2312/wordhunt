# BLUEPRINT: Word Hunt Solver and Board Generator

> Living document. Last updated: 2026-12-03

## 1. Core mechanism (one sentence)

A word-search engine takes a 4x4 letter grid plus a word list and returns every valid word (length ≥ 3) traceable by moving to neighbouring cells without reusing a cell, scored by word length; a board generator repeatedly builds random English-frequency-weighted boards until one contains enough valid words to be worth playing.

**Why this is the core:** the DFS-with-trie solver is the riskiest, least-understood part; everything else (UI, timer, high scores, deployment) is commodity or polish that proves nothing if the solver and generator are wrong.

## 2. v1 scope

| In v1 | Out of v1 (goes to DLC) | Fake or hard-code for now |
|---|---|---|
| Word-list loader and cleaner | 3-minute timer mode | Word list fetched live; bundled as a static file instead |
| Trie-based solver with visited-set backtracking | Best-score persistence (localStorage) | |
| Board generator with frequency-weighted letters + vowel guard | Difficulty labels (Easy/Medium/Hard) | |
| Keep board only if it meets a minimum word count (rejection sampling, attempt cap) | Board quality metrics panel | |
| Playable UI: 4x4 grid, tap-to-build word, validate, score, show found words | Path visualization (click word to highlight route) | |
| Reveal-all-words button showing missed words | Phone-specific responsive tweaks beyond a single-column layout | |
| Clear per-failure message (too short, not in dictionary, untraceable, already found) | Deployment to GitHub Pages / Netlify | |

**Protected (never cut):** validate input at the entry layer (empty, non-letters, repeated submission, spaces, uppercase); no silent failure — every load/solve/generate error shows a message with retry; attempt cap on board generation to prevent infinite loops; word list never stored as a secret.

## 3. Buy vs build

| Concern | Decision | Choice | Wrapped by module | Exit path | Verified (date/source) |
|---|---|---|---|---|---|
| Word list | build (library-free) | Online `en_50k.txt` ∩ `enable1.txt` (32,092 words, 3–16 letters) | `wordlist/` | swap URLs or local file | 2026-12-03, online fetch + ENABLE1 |
| Hosting | buy | Flask backend + vanilla static frontend | `app.py`, `static/` | standard WSGI / Python host | 2026-12-03 |
| DOM rendering / UI | build | vanilla JS + HTML/CSS, no framework | `static/` | plain DOM API; swap any framework | n/a |

## 4. Flows (max 1-3 for v1)

**Flow 1: Solve a board**
1. [entry] `solve(board, wordList)` called after board generation or new game
2. [brain] `solve(board)`: DFS from every cell, visited set per path with backtrack, trie prefix pruning
3. [module: `solver/`] `findWords(board)` returns `{word, path, score}` for each valid word
4. [data] read word list from `wordlist/cleanedWords`

**Flow 2: Generate a playable board**
1. [entry] `generateBoard(targetMinWords, maxAttempts)`
2. [brain] loop: build board → solve → count words → keep if ≥ target, else retry until cap
3. [module: `generator/`] `makeBoard()` + `shouldKeep(board, targetMinWords)`
4. [module: `letters/`] `randomLetter()` frequency-weighted with vowel guard
5. [data] none persistent; board held in memory

**Flow 3: Play and validate a word**
1. [entry] user taps/drags tiles or types and submits
2. [brain] `validateWord(candidate, board, foundSet)` returns accepted or a specific failure reason
3. [module: `solver/`] `isTraceable(candidate, board)` path check
4. [module: `wordlist/`] `hasWord(candidate)` membership check
5. [data] update found-words list and running score in UI state

## 5. Layers and modules

```
word-hunt/
  app.py                # entry layer: Flask routes, API validation, no business rules
  static/
    index.html          # frontend HTML shell
    app.js              # frontend entry layer: DOM wiring, tap/drag, API calls
    style.css           # responsive 4x4 grid + path highlight styles
  brain/
    solve.py            # solve(board, vocabulary) — Flow 1
    generate.py         # generate_board(target, cap, find_words) — Flow 2
    validate.py         # validate_word(candidate, board, found, vocabulary) — Flow 3
  solver/
    interface.py        # find_words(board, vocabulary), is_traceable(word, board)
    trie.py             # Trie: insert, has_word, has_prefix (cached for frozenset)
    dfs.py              # DFS with visited set + backtracking
  generator/
    interface.py        # make_board(), should_keep(board, find_words, target), generate_board(...)
    board.py            # 4x4 grid representation
  letters/
    interface.py        # random_letter(), random_board()
    weights.py          # English-frequency table, 3–7 vowel guard, Q excluded
  wordlist/
    interface.py        # load_list(path), load_online_vocabulary(...), clean(words), has_word(...)
    loader.py           # file + cached HTTP(S) fetcher
  tests/
    test_interfaces.py  # interface tests per module
    test_app.py         # Flask API + frontend wiring + URL loader tests
```

| Module | Hides this decision | Public interface (names only) | Likely replaced by |
|---|---|---|---|
| `solver/` | search algorithm + data structure | `find_words`, `is_traceable` | brute-force list scan, different pruning |
| `generator/` | board quality policy + retry loop | `make_board`, `should_keep`, `generate_board` | different target metric, no vowel guard |
| `letters/` | letter distribution + vowel policy | `random_letter`, `random_board` | uniform random, bigram-aware generator |
| `wordlist/` | list source + cleaning rules | `load_list`, `load_online_vocabulary`, `clean`, `has_word` | another word list, local dictionary |
| `static/` | DOM + input modality | `index.html`, `app.js`, `style.css` | canvas/WebGL, mobile-native UI |

Dependency rule: `app.py` / `static/app.js` (entry) → `brain/` → `solver/`/`generator/`/`wordlist/`/`letters/`. Only `interface.py` files are imported across folders. Nothing imports a module's internals.

## 6. Build order (walking skeleton first)

1. Walking skeleton: hard-coded 4x4 board → `findWords()` via trie + DFS → print found words to console (no UI, no generator).
2. Add `isTraceable(word, board)` for single-word validation.
3. Add `wordlist/` loader + cleaner; run skeleton against the real ENABLE list.
4. Add `generator/` `makeBoard()` + `shouldKeep()` with vowel guard and attempt cap; generate a board that meets a word-count target.
5. Add `brain/` orchestration: `solve(board)`, `generateBoard(target, cap)`, `validateWord(candidate, board, found)`.
6. Add `ui/` rendering: 4x4 grid, tap-to-build word, validate, score, show found words + reveal-all.
7. Add one interface test per module (solver, generator, letters, wordlist, ui).
8. Polish error handling: load failure, empty input, untraceable word, impossible target message.

## 7. "v1 done" checklist

- [x] Core flow works end to end: generate board → solve → play → validate → score, on real (not mocked) infrastructure
- [x] Each module has a test through its `interface.py`
- [x] Protected items in place: input validation, no silent failure, attempt cap
- [x] This blueprint matches the code

## 8. DLC backlog

| Feature | Status | Shape (new flow / new module) | Touches core internals? |
|---|---|---|---|
| 3-minute timer mode | Done | countdown timer + toggle + auto-reveal in `static/` | no |
| Best score (localStorage) | Done | `wordHuntBestScore` persistence in `static/app.js` | no |
| Difficulty labels (Easy/Medium/Hard) | Backlog | new function in `generator/` | no |
| Path visualization | Done | click any found or missed word to highlight route | no |
| Phone-responsive layout | Done | CSS media query in `static/style.css` | no |
| Deploy to GitHub Pages / Netlify | Backlog | deployment config only | no |
| Benchmark: trie vs brute force | Backlog | standalone script, no core change | no |

## 9. Risks and open questions

- Solver performance on dense boards: trie pruning should keep it fast, but worst-case path count on 4x4 is large; test with vowel-heavy boards.
- ENABLE list size (~173k words) load time in browser; measure and consider lazy load if slow.
- Vowel guard (3–7 vowels) and Q exclusion are tuning knobs; calibrate against real word-count distribution before locking thresholds.
- "Same word reachable by multiple paths, counted once" must be enforced at the solver level (dedupe by word string), not relied on from the UI.
