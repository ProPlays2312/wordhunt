/* static/app.js — entry layer for the frontend. DOM wiring only, no business rules.

Calls the backend API (one brain function per flow) and shapes the DOM output.
*/

const API = "/api";

const FALLBACK_BOARD = [
  ["C", "A", "T", "E"],
  ["R", "S", "T", "N"],
  ["P", "L", "E", "A"],
  ["T", "R", "E", "E"],
];

const state = {
  board: [],
  found: new Set(),        // set of accepted word strings
  score: 0,
  currentPath: [],         // [{r,c}, ...] for the word being built
  allWords: [],            // [{word,path,score}, ...] from /api/solve
  showingAll: false,
};

// DOM refs
const boardEl = document.getElementById("board");
const messageEl = document.getElementById("message");
const scoreEl = document.getElementById("score");
const currentWordEl = document.getElementById("current-word");
const foundListEl = document.getElementById("found-list");
const allListEl = document.getElementById("all-list");
const allWordsEl = document.getElementById("all-words");
const wordInput = document.getElementById("word-input");
const newGameBtn = document.getElementById("new-game");
const revealAllBtn = document.getElementById("reveal-all");
const submitWordBtn = document.getElementById("submit-word");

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
    const data = await apiPost("/api/generate", {
      target_min_words: 8,
      max_attempts: 1000,
    });
    if (data.error) {
      showMessage("Server couldn't build a board — using a starter board.", "warn");
      return FALLBACK_BOARD;
    }
    return data.board;
  } catch (err) {
    showMessage("Can't reach the server — using a starter board.", "warn");
    console.error(err);
    return FALLBACK_BOARD;
  }
}

async function validateWord(candidate) {
  return apiPost("/api/validate", {
    candidate,
    board: state.board,
    found: Array.from(state.found),
  });
}

async function solveBoard() {
  return apiPost("/api/solve", { board: state.board });
}

// ---------- Rendering ----------

function renderBoard() {
  boardEl.innerHTML = "";
  state.board.forEach((row, r) => {
    row.forEach((letter, c) => {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.style.width = "64px";
      tile.style.height = "64px";
      tile.textContent = letter;
      tile.dataset.r = r;
      tile.dataset.c = c;
      boardEl.appendChild(tile);
    });
  });
}

function renderScore() {
  scoreEl.textContent = `Score: ${state.score}`;
}

function renderCurrentWord() {
  if (!currentWordEl) return;
  const word = currentWord();
  currentWordEl.textContent = word ? `Building: ${word.toUpperCase()}` : "";
  currentWordEl.classList.toggle("has-word", !!word);
}

function renderFound() {
  foundListEl.innerHTML = "";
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
  const foundSet = state.found;
  for (const entry of state.allWords) {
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

function highlightWord(word) {
  clearPathHighlight();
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

function showMessage(text, kind = "error") {
  messageEl.textContent = text;
  messageEl.className = kind;
  messageEl.style.display = "block";
}

function hideMessage() {
  messageEl.style.display = "none";
}

// ---------- Word building (tap / drag) ----------

let isDragging = false;

function getTileEl(r, c) {
  return boardEl.querySelector(`.tile[data-r="${r}"][data-c="${c}"]`);
}

function startCell(tile) {
  if (isDragging) return;
  const r = +tile.dataset.r;
  const c = +tile.dataset.c;
  state.currentPath = [{ r, c }];
  tile.classList.add("selected");
  renderCurrentWord();
}

function extendCell(tile) {
  if (!isDragging || state.currentPath.length === 0) return;
  const last = state.currentPath[state.currentPath.length - 1];
  const r = +tile.dataset.r;
  const c = +tile.dataset.c;
  const used = state.currentPath.some((p) => p.r === r && p.c === c);
  if (used) return;
  const dr = Math.abs(r - last.r);
  const dc = Math.abs(c - last.c);
  if (dr <= 1 && dc <= 1) {
    state.currentPath.push({ r, c });
    tile.classList.add("selected");
    renderCurrentWord();
  }
}

function currentWord() {
  return state.currentPath.map((p) => state.board[p.r][p.c]).join("");
}

async function submitCurrent() {
  const word = currentWord();
  if (!word) return;
  await tryWord(word);
  clearSelection();
}

async function tryWord(candidate) {
  const cleaned = candidate.replace(/[^a-z]/gi, "").toLowerCase();
  if (!cleaned) {
    showMessage("Enter a word.", "error");
    return;
  }
  hideMessage();
  try {
    const data = await validateWord(cleaned);
    if (data.accepted) {
      state.found.add(cleaned);
      state.score += cleaned.length;
      renderScore();
      renderFound();
      showMessage(`+${cleaned.length} — "${cleaned.toUpperCase()}"`, "ok");
    } else {
      showMessage(failureMessage(data.reason, cleaned), "error");
    }
  } catch (err) {
    showMessage("Validation failed. Is the server running?", "error");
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
  renderCurrentWord();
}

// ---------- Event wiring ----------

boardEl.addEventListener("mousedown", (e) => {
  const tile = e.target.closest(".tile");
  if (!tile) return;
  isDragging = true;
  startCell(tile);
});

boardEl.addEventListener("mouseenter", (e) => {
  const tile = e.target.closest(".tile");
  if (!tile) return;
  extendCell(tile);
});

boardEl.addEventListener("mouseup", () => {
  if (isDragging) submitCurrent();
});

newGameBtn.addEventListener("click", async () => {
  state.found = new Set();
  state.score = 0;
  state.allWords = [];
  state.showingAll = false;
  allWordsEl.style.display = "none";
  clearSelection();
  clearPathHighlight();
  renderScore();
  renderFound();
  showMessage("Generating board…", "info");
  const board = await fetchBoard();
  state.board = board;
  renderBoard();
  renderScore();
  showMessage("New game. Find words!", "ok");
});

revealAllBtn.addEventListener("click", async () => {
  if (!state.board || state.board.length === 0) {
    showMessage("Start a new game first.", "error");
    return;
  }
  try {
    const data = await solveBoard();
    state.allWords = data.words || [];
    state.showingAll = true;
    allWordsEl.style.display = "block";
    renderAll();
    showMessage(`${state.allWords.length} words on this board.`, "ok");
  } catch (err) {
    showMessage("Could not reveal words. Is the server running?", "error");
    console.error(err);
  }
});

submitWordBtn.addEventListener("click", () => {
  const word = wordInput.value.trim();
  wordInput.value = "";
  tryWord(word);
});

wordInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    const word = wordInput.value.trim();
    wordInput.value = "";
    tryWord(word);
  }
});

// ---------- Boot ----------

document.addEventListener("DOMContentLoaded", async () => {
  showMessage("Generating board…", "info");
  const board = await fetchBoard();
  state.board = board;
  renderBoard();
  renderScore();
  renderCurrentWord();
  showMessage("New game. Find words!", "ok");
});
