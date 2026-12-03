# Word Hunt: Final Winning Plan

**Problem 6: Word Hunt Solver and Board Generator.** A playable, deployed 4x4 word game with a solver and board generator.

## 1. Strategy in one paragraph

Around 30 people will build a correct basic solver, so correctness alone only gets into the top 30 of 300. To be in the top 10, this project must be (a) bug-free and robust, (b) the only one that is a real, deployed game anyone can open from a link, and (c) explained clearly. The scope is deliberately small: four differentiators, each finished properly, rather than many half-done features.

## 2. Final decisions

| Topic | Decision | Why |
|---|---|---|
| Stack | Plain HTML, CSS and JavaScript. No framework, no backend. | Deploys free as a static site, and you can explain every line in the demo. |
| Word list | ENABLE (about 173k words, public domain). Cleaned on load: lowercase, letters only, length 3 to 16, deduplicated. | Realistic vocabulary, no licensing issues, small enough to load in the browser. |
| Letter generation | English-frequency weighted random letters, with a vowel guard (3 to 7 vowels per board). Q excluded. | Easy to explain and tune; avoids unplayable boards full of consonants. Excluding Q avoids the Qu tile complexity. |
| Word entry | Both: tap or drag tiles to build a word, and typing in a text box. | Tapping suits phones; typing suits keyboards. Both feed the same validator. |
| Scoring | Points equal word length, exactly as the problem statement says. | Matches the evaluation rubric. No risk of being marked as deviating. |
| Minimum word length | 3 letters (a constant that is easy to change). | Standard for this type of game. |
| Timer | Optional 3-minute mode, built last only if everything else is done. | Adds game feel but is not required by the rubric. |
| Best score saving | Optional, saved in the browser (localStorage), built last. | Cheap polish. No backend needed. |
| Hosting | GitHub Pages or Netlify. | Free, quick, gives a shareable link for the demo. |

## 3. Features in scope

- **Play mode:** the player finds words, the app validates them, shows the path on the grid, and scores them. A "Reveal all words" button then shows everything, with missed words styled differently.
- **Path visualization:** clicking any word in a list highlights its route on the grid, with the order of the letters shown.
- **Board quality metrics:** total words, total score, longest word, and a difficulty label (Easy, Medium, Hard) based on word count.
- **Realistic letter generation:** frequency-weighted letters plus a minimum word count check, so every board is worth playing.

Everything else is out of scope unless time remains.

## 4. Task list (build in this order)

### Phase 1: Engine (test in the console, no UI)

1. Download the ENABLE word list. Write the loader and cleaner (lowercase, letters only, length 3 to 16, deduplicate).
2. Build the trie with insert and a prefix-exists check.
3. Define the board as a 4x4 array. Write the neighbours function: 8 directions, no wrap-around.
4. Write the solver: DFS from every cell, a visited set per path (unmarked on backtrack), and pruning when the prefix is not in the trie. Return each word with its path.
5. Write the scoring function (points equal length).
6. Write 8 to 10 tests: known board with known words, no cell reuse, no wrap-around, duplicate paths counted once, empty or invalid board, minimum length rule.

### Phase 2: Board generation

7. Write the weighted letter generator with the vowel guard.
8. Write generate, solve, keep if the word count meets the target. Cap the attempts and show a clear message if the target cannot be reached.
9. Calibrate: generate about 1,000 boards, look at the word count distribution, and set the Easy, Medium and Hard thresholds from the percentiles.
10. Compute board metrics: total words, total score, longest word, difficulty label.

### Phase 3: Playable UI

11. Render the 4x4 grid and a New Game button.
12. Add word entry: tap or drag across tiles, and a text box with Enter to submit.
13. Add the validator with a specific message for each failure: too short, not in the dictionary, cannot be traced on the board, already found.
14. Show the found-words list with per-word score and a running total.
15. Add the Reveal all words button. Missed words appear in a different style from found words.
16. Add path visualization: click a word to highlight its route on the grid.
17. Add the board quality panel.

### Phase 4: Robustness

18. Word list problems: failed or empty load shows a message with a retry button; a loading indicator while it loads.
19. Input edge cases: empty input, non-letters, repeated submissions, spaces and uppercase typing, and a target that cannot be met.
20. Make it work on phone screens and with the keyboard (Tab, Enter). Check at about 375 px width.

### Phase 5: Ship

21. Deploy as a static site and test the live link on a phone.
22. Write the README: how it works, edge cases handled, and the explanation points below.
23. Rehearse the 3-minute demo on the deployed URL, not localhost.

### Optional extras (only if everything above is done)

- 3-minute timer mode.
- Best score saved in the browser.
- Benchmark: trie solver versus brute force over the whole word list, to show the speedup.

## 5. Edge cases to list in the README and show in the demo

- Word list missing, empty, or unreadable.
- Word list contains blanks, duplicates, uppercase, digits or punctuation.
- Word too short, not in the dictionary, not traceable on the board, or already found.
- Same word reachable by multiple paths, counted once.
- Cell reuse within a word, and wrap-around across edges, both rejected.
- Target word count that cannot be reached within the attempt cap.
- Empty, non-letter, or oversized input in the text box.

## 6. Demo script (about 3 minutes)

1. Open the deployed link on a phone or laptop. Start a new game and point out the board quality panel.
2. Find two or three words by tapping tiles. Show the score going up.
3. Try failures: a too-short word, a fake word, a repeated word, a word that cannot be traced. Show each message.
4. Click a found word to show its route highlighted on the grid.
5. Press Reveal all words and show missed words and the total.
6. Show the missing word list case (or a forced load failure) and the impossible-target message.
7. Show the tests passing.

## 7. Explanation talking points

- **Why a trie:** it lets the search abandon a path the moment the current letters are not the start of any word, which turns a huge search into a small one.
- **Why a visited set with backtracking:** it guarantees no cell is reused within one word; the cell is unmarked when the search returns so other paths can use it.
- **Complexity, honestly:** the worst case is bounded by the number of possible paths on a 4x4 board, but pruning makes it fast in practice.
- **Why weighted letters:** uniform random letters give too many rare letters and few vowels; frequency weights mimic real English, so boards contain more words.
- **The generator is rejection sampling:** generate, test, keep or retry. The attempt cap prevents an infinite loop.
- **One design decision you made and why:** for example, excluding Q, or the vowel guard.

## 8. Common ways to lose points

- Reusing a cell, or allowing wrap-around.
- Counting the same word twice.
- Crashing on a bad file or bad input.
- Not being able to explain your own code. Know every line.
- Spending too long on styling. Keep it clean and simple; functionality matters more.
- Demoing on localhost that fails to start. Use the deployed link, with a backup screen recording.
