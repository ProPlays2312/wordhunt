/* static/app.js — entry layer for the frontend. DOM wiring only, no business rules.

Word entry is tap/drag only: build a word from adjacent tiles, then press
"Play word" (or Enter). New game / new best score / time's up are shown as
popup screens instead of a top banner.
*/

const API = "/api";
const ROUND_SECONDS = 180;
const BEST_SCORE_KEY = "wordHuntBestScore";

const FALLBACK_BOARD = [
  ["C", "A", "T", "E"],
  ["R", "S", "T", "N"],
  ["P", "L", "E", "A"],
  ["T", "R", "E", "E"],
];

function loadBestScore() {
  try {
    const val = parseInt(localStorage.getItem(BEST_SCORE_KEY) || "0", 10);
    return Number.isFinite(val) && val > 0 ? val : 0;
  } catch {
    return 0;
  }
}

function saveBestScore(score) {
  try {
    localStorage.setItem(BEST_SCORE_KEY, String(score));
  } catch {
    // ignore storage errors
  }
}

const state = {
  board: [],
  found: new Set(),        // set of accepted word strings
  score: 0,
  bestScore: loadBestScore(),
  currentPath: [],         // [{r,c}, ...] for the word being built
  allWords: [],            // [{word,path,score}, ...] from /api/solve
  showingAll: false,
  timerEnabled: true,
  timerStarted: false,
  secondsLeft: ROUND_SECONDS,
  timerId: null,
  roundOver: false,
  bestAtRoundStart: 0,     // best score before this round (for the end-of-game popup)
  showingFeedback: false,  // word box is showing a message instead of the built word
};

// DOM refs
const boardEl = document.getElementById("board");
const scoreEl = document.getElementById("score");
const bestScoreEl = document.getElementById("best-score");
const timerEl = document.getElementById("timer");
const currentWordEl = document.getElementById("current-word");
const foundListEl = document.getElementById("found-list");
const foundCountEl = document.getElementById("found-count");
const foundEmptyEl = document.getElementById("found-empty");
const allListEl = document.getElementById("all-list");
const allCountEl = document.getElementById("all-count");
const allWordsEl = document.getElementById("all-words");
const playWordBtn = document.getElementById("play-word");
const clearWordBtn = document.getElementById("clear-word");
const newGameBtn = document.getElementById("new-game");
const toggleTimerBtn = document.getElementById("toggle-timer");
const revealAllBtn = document.getElementById("reveal-all");
const modalOverlay = document.getElementById("modal-overlay");
const modalIcon = document.getElementById("modal-icon");
const modalTitle = document.getElementById("modal-title");
const modalText = document.getElementById("modal-text");
const modalAction = document.getElementById("modal-action");

// ---------- API helpers ----------

async function apiPost(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}

async function fetchBoard() {
  try {
    const data = await apiPost("/generate", {
      target_min_words: 8,
      max_attempts: 1000,
    });
    if (data.error) {
      showFeedback("Server couldn't build a board — using a starter board.", "warn");
      return FALLBACK_BOARD;
    }
    return data.board;
  } catch (err) {
    showFeedback("Can't reach the server — using a starter board.", "warn");
    console.error(err);
    return FALLBACK_BOARD;
  }
}

async function validateWord(candidate) {
  return apiPost("/validate", {
    candidate,
    board: state.board,
    found: Array.from(state.found),
  });
}

async function solveBoard() {
  return apiPost("/solve", { board: state.board });
}

// ---------- Feedback (shown in the word box above the board) ----------

function showFeedback(text, kind = "error") {
  if (!currentWordEl) return;
  state.showingFeedback = true;
  currentWordEl.textContent = text;
  currentWordEl.className = `is-feedback ${kind}`;
  if (playWordBtn) playWordBtn.disabled = true;
  if (clearWordBtn) clearWordBtn.disabled = true;
}

function clearFeedback() {
  state.showingFeedback = false;
  if (currentWordEl) currentWordEl.className = "";
  renderCurrentWord();
}

// ---------- Popup screens ----------

function showModal({ icon, title, text, action = "Play", onAction = null }) {
  if (!modalOverlay) return;
  modalIcon.textContent = icon;
  modalTitle.textContent = title;
  modalText.textContent = text;
  modalAction.textContent = action;
  modalAction.onclick = () => {
    hideModal();
    if (onAction) onAction();
  };
  modalOverlay.hidden = false;
  modalAction.focus();
}

function hideModal() {
  if (modalOverlay) modalOverlay.hidden = true;
}

if (modalOverlay) {
  modalOverlay.addEventListener("click", (e) => {
    if (e.target === modalOverlay) hideModal();
  });
}

// ---------- Rendering ----------

function renderBoard() {
  boardEl.innerHTML = "";
  state.board.forEach((row, r) => {
    row.forEach((letter, c) => {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.textContent = letter;
      tile.dataset.r = r;
      tile.dataset.c = c;
      boardEl.appendChild(tile);
    });
  });
}

function renderScore() {
  scoreEl.textContent = String(state.score);
  if (bestScoreEl) bestScoreEl.textContent = String(state.bestScore);
}

function formatTime(secs) {
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}

function renderTimer() {
  if (!timerEl) return;
  if (!state.timerEnabled) {
    timerEl.textContent = "∞";
    timerEl.className = "timer off";
    return;
  }
  timerEl.textContent = formatTime(state.secondsLeft);
  timerEl.className = state.secondsLeft <= 20 ? "timer low" : "timer";
}

function stopTimer() {
  if (state.timerId !== null) {
    clearInterval(state.timerId);
    state.timerId = null;
  }
}

function startTimer() {
  stopTimer();
  renderTimer();
  if (!state.timerEnabled || !state.timerStarted || state.roundOver) return;
  state.timerId = setInterval(() => {
    if (state.secondsLeft <= 1) {
      state.secondsLeft = 0;
      renderTimer();
      endRound();
      return;
    }
    state.secondsLeft -= 1;
    renderTimer();
  }, 1000);
}

function startTimerIfNeeded() {
  if (state.timerStarted || state.roundOver) return;
  state.timerStarted = true;
  startTimer();
}

// Game ends on: time up, user clicks "Show all words", or all words found.
// The best-score popup is shown here only, never during play.
async function endGame(reason) {
  if (state.roundOver) return;
  stopTimer();
  state.roundOver = true;
  boardEl.classList.add("game-over");
  clearSelection();
  await revealAllWords();

  const beatBest = state.score > state.bestAtRoundStart;
  const stats = `You scored ${state.score} points and found ${state.found.size} ${state.found.size === 1 ? "word" : "words"}.`;
  const startOver = { action: "New game", onAction: () => startNewGame(false) };

  if (reason === "timeUp") {
    showModal({
      icon: beatBest ? "🏆" : "⏰",
      title: beatBest ? "New best score!" : "Time's up!",
      text: beatBest ? `${stats} You beat your record!` : `${stats} Your best is ${state.bestScore}.`,
      ...startOver,
    });
  } else if (reason === "allWords") {
    showModal({
      icon: beatBest ? "🏆" : "🎉",
      title: beatBest ? "New best score!" : "All words found!",
      text: beatBest ? `${stats} You found every word and beat your record!` : `${stats} You found every word on the board!`,
      ...startOver,
    });
  } else if (beatBest) {
    // User clicked "Show all words" and beat their record.
    showModal({
      icon: "🏆",
      title: "New best score!",
      text: `${stats} You beat your record!`,
      ...startOver,
    });
  }
}

async function endRound() {
  await endGame("timeUp");
}

function renderCurrentWord() {
  if (!currentWordEl || state.showingFeedback) return;
  const word = currentWord();
  currentWordEl.textContent = word ? word.toUpperCase() : "—";
  currentWordEl.className = word ? "has-word" : "";
  if (playWordBtn) playWordBtn.disabled = !word || state.roundOver;
  if (clearWordBtn) clearWordBtn.disabled = !word;
}

function renderFound() {
  foundListEl.innerHTML = "";
  if (foundCountEl) foundCountEl.textContent = String(state.found.size);
  if (foundEmptyEl) foundEmptyEl.style.display = state.found.size === 0 ? "block" : "none";
  for (const word of state.found) {
    const li = document.createElement("li");
    li.className = "found-item";
    li.dataset.word = word;
    li.addEventListener("click", () => highlightWord(word));

    const span = document.createElement("span");
    span.className = "word-text";
    span.textContent = word.toUpperCase();

    const scoreSpan = document.createElement("span");
    scoreSpan.className = "score-badge";
    scoreSpan.textContent = `+${word.length}`;

    li.appendChild(span);
    li.appendChild(scoreSpan);
    foundListEl.appendChild(li);
  }
}

function renderAll() {
  allListEl.innerHTML = "";
  if (allCountEl) allCountEl.textContent = String(state.allWords.length);
  const foundSet = state.found;
  const sorted = [...state.allWords].sort(
    (a, b) => b.word.length - a.word.length || a.word.localeCompare(b.word)
  );
  for (const entry of sorted) {
    const li = document.createElement("li");
    li.className = foundSet.has(entry.word) ? "found" : "missed";
    li.textContent = entry.word.toUpperCase();
    li.addEventListener("click", () => highlightWord(entry.word));
    allListEl.appendChild(li);
  }
}

function clearPathHighlight() {
  document.querySelectorAll(".tile.path").forEach((t) => t.classList.remove("path"));
  document.querySelectorAll(".tile.numbered").forEach((t) => {
    t.classList.remove("numbered");
    t.removeAttribute("data-step");
  });
}

async function highlightWord(word) {
  clearPathHighlight();
  if (state.allWords.length === 0 && state.board.length > 0) {
    try {
      const data = await solveBoard();
      state.allWords = data.words || [];
    } catch {
      return;
    }
  }
  const entry = state.allWords.find((e) => e.word === word);
  if (entry) drawPath(entry.path);
}

function drawPath(path) {
  path.forEach(([r, c], i) => {
    const tile = boardEl.querySelector(`.tile[data-r="${r}"][data-c="${c}"]`);
    if (tile) {
      tile.classList.add("path");
      tile.dataset.step = i + 1;
      tile.classList.add("numbered");
    }
  });
}

// ---------- Word building (tap / drag) ----------

let isDragging = false;
let dragMoved = false;
let pointerDownTile = null;
let pathWasEmptyOnDown = true;

function getTileEl(r, c) {
  return boardEl.querySelector(`.tile[data-r="${r}"][data-c="${c}"]`);
}

function selectTile(tile) {
  clearPathHighlight();
  state.showingFeedback = false;
  currentWordEl.className = "";
  const r = +tile.dataset.r;
  const c = +tile.dataset.c;
  state.currentPath = [{ r, c }];
  document.querySelectorAll(".tile.selected").forEach((t) => t.classList.remove("selected"));
  tile.classList.add("selected");
  renderCurrentWord();
}

function popLastTile() {
  if (state.currentPath.length === 0) return;
  const removed = state.currentPath.pop();
  const tile = getTileEl(removed.r, removed.c);
  if (tile) tile.classList.remove("selected");
  renderCurrentWord();
}

function extendCell(tile) {
  if (state.currentPath.length === 0) return false;
  const last = state.currentPath[state.currentPath.length - 1];
  const r = +tile.dataset.r;
  const c = +tile.dataset.c;
  const used = state.currentPath.some((p) => p.r === r && p.c === c);
  if (used) return false;
  const dr = Math.abs(r - last.r);
  const dc = Math.abs(c - last.c);
  if (dr <= 1 && dc <= 1) {
    state.currentPath.push({ r, c });
    tile.classList.add("selected");
    renderCurrentWord();
    return true;
  }
  return false;
}

function currentWord() {
  return state.currentPath.map((p) => state.board[p.r][p.c]).join("");
}

async function submitCurrent() {
  if (state.roundOver) return;
  const word = currentWord();
  if (!word) return;
  clearSelection();
  await tryWord(word);
}

async function tryWord(candidate) {
  if (state.roundOver) {
    showFeedback("Round over! Start a New Game to play again.", "warn");
    return;
  }
  const cleaned = candidate.replace(/[^a-z]/gi, "").toLowerCase();
  if (!cleaned) return;
  clearFeedback();
  try {
    const data = await validateWord(cleaned);
    if (data.accepted) {
      state.found.add(cleaned);
      state.score += cleaned.length;
      if (state.score > state.bestScore) {
        state.bestScore = state.score;
        saveBestScore(state.bestScore);
      }
      renderScore();
      renderFound();
      showFeedback(`+${cleaned.length} — "${cleaned.toUpperCase()}"`, "ok");
      // Finding every word ends the game (best-score popup shown at end).
      if (state.allWords.length > 0 && state.found.size >= state.allWords.length) {
        await endGame("allWords");
      }
    } else {
      showFeedback(failureMessage(data.reason, cleaned), "error");
    }
  } catch (err) {
    showFeedback("Validation failed. Is the server running?", "error");
    console.error(err);
  }
}

function failureMessage(reason, word) {
  const upper = word.toUpperCase();
  switch (reason) {
    case "too_short": return `"${upper}" is too short (minimum 3 letters).`;
    case "not_in_dictionary": return `"${upper}" is not in the dictionary.`;
    case "untraceable": return `"${upper}" cannot be traced on this board.`;
    case "already_found": return `You already found "${upper}".`;
    default: return `Invalid word: "${upper}".`;
  }
}

function clearSelection() {
  state.currentPath = [];
  document.querySelectorAll(".tile.selected").forEach((t) => t.classList.remove("selected"));
  isDragging = false;
  state.showingFeedback = false;
  if (currentWordEl) currentWordEl.className = "";
  renderCurrentWord();
}

// ---------- Board pointer interaction ----------

boardEl.addEventListener("pointerdown", (e) => {
  if (state.roundOver || !modalOverlay.hidden) return;
  const tile = e.target.closest(".tile");
  if (!tile) return;
  e.preventDefault();
  startTimerIfNeeded();
  isDragging = true;
  dragMoved = false;
  pointerDownTile = tile;
  pathWasEmptyOnDown = state.currentPath.length === 0;
  if (pathWasEmptyOnDown) selectTile(tile);
});

boardEl.addEventListener("pointermove", (e) => {
  if (!isDragging) return;
  const el = document.elementFromPoint(e.clientX, e.clientY);
  const tile = el && el.closest(".tile");
  if (!tile || tile === pointerDownTile) return;
  if (!dragMoved && !pathWasEmptyOnDown) selectTile(pointerDownTile);
  if (extendCell(tile)) dragMoved = true;
});

document.addEventListener("pointerup", () => {
  if (!isDragging) return;
  const tile = pointerDownTile;
  const moved = dragMoved;
  const wasEmpty = pathWasEmptyOnDown;
  isDragging = false;
  dragMoved = false;
  pointerDownTile = null;

  if (moved) {
    submitCurrent();
    return;
  }

  // Single click/tap on a tile: build word step-by-step.
  if (!tile || wasEmpty) return;
  const r = +tile.dataset.r;
  const c = +tile.dataset.c;
  const last = state.currentPath[state.currentPath.length - 1];
  if (last && last.r === r && last.c === c) {
    popLastTile();
  } else if (!extendCell(tile)) {
    selectTile(tile);
  }
});

document.addEventListener("pointercancel", () => {
  if (isDragging) clearSelection();
});

// ---------- Actions ----------

async function revealAllWords() {
  if (!state.board || state.board.length === 0) {
    showFeedback("Start a new game first.", "error");
    return;
  }
  try {
    if (state.allWords.length === 0) {
      const data = await solveBoard();
      state.allWords = data.words || [];
    }
    state.showingAll = true;
    allWordsEl.style.display = "block";
    renderAll();
    showFeedback(`${state.allWords.length} words on this board.`, "ok");
  } catch (err) {
    showFeedback("Could not reveal words. Is the server running?", "error");
    console.error(err);
  }
}

let isGenerating = false;

async function startNewGame(showIntro = false) {
  if (isGenerating) return;
  isGenerating = true;
  newGameBtn.disabled = true;
  stopTimer();
  boardEl.classList.remove("game-over");
  state.bestAtRoundStart = state.bestScore;
  state.found = new Set();
  state.score = 0;
  state.allWords = [];
  state.showingAll = false;
  state.roundOver = false;
  state.timerStarted = false;
  state.secondsLeft = ROUND_SECONDS;
  allWordsEl.style.display = "none";
  clearSelection();
  clearPathHighlight();
  clearFeedback();
  renderScore();
  renderFound();
  renderTimer();
  showFeedback("Generating board…", "info");
  try {
    const board = await fetchBoard();
    state.board = board;
    renderBoard();
    renderScore();
    renderCurrentWord();
    // Solve once up front so we can detect "all words found" during play.
    try {
      const solved = await solveBoard();
      state.allWords = solved.words || [];
    } catch {
      state.allWords = [];
    }
    clearFeedback();
    if (showIntro) {
      showModal({
        icon: "🎲",
        title: "New game",
        text: "Your board is ready. Tap or drag adjacent letters to build a word, then press Play word. The 3-minute timer starts with your first word.",
        action: "Play",
      });
    }
  } finally {
    isGenerating = false;
    newGameBtn.disabled = false;
  }
}

newGameBtn.addEventListener("click", () => startNewGame(true));

if (toggleTimerBtn) {
  toggleTimerBtn.addEventListener("click", () => {
    state.timerEnabled = !state.timerEnabled;
    toggleTimerBtn.textContent = state.timerEnabled ? "Timer: On" : "Timer: Off";
    if (state.timerEnabled) startTimer();
    else { stopTimer(); renderTimer(); }
  });
}

revealAllBtn.addEventListener("click", () => {
  if (state.roundOver) return;
  endGame("reveal"); // clicking "Show all words" ends the round
});

if (playWordBtn) playWordBtn.addEventListener("click", submitCurrent);
if (clearWordBtn) clearWordBtn.addEventListener("click", clearSelection);

document.addEventListener("keydown", (e) => {
  if (!modalOverlay.hidden) return; // let the popup handle input
  if (e.key === "Escape" && state.currentPath.length > 0) {
    clearSelection();
  } else if (e.key === "Enter" && state.currentPath.length > 0) {
    e.preventDefault();
    submitCurrent();
  }
});

// ---------- Boot ----------

document.addEventListener("DOMContentLoaded", () => startNewGame(false));
