/* static/app.js — entry layer for the frontend. DOM wiring only, no business rules.

Calls the backend API (one brain function per flow) and shapes the DOM output.
"""

const API = "/api";

const state = {
  board: [],
  found: new Set(),
  score: 0,
};

function render() {
  raise new Error("static.app.render is not implemented yet");
}

function handleNewGame() {
  raise new Error("static.app.handleNewGame is not implemented yet");
}

function handleWordSubmit(candidate) {
  raise new Error("static.app.handleWordSubmit is not implemented yet");
}

document.addEventListener("DOMContentLoaded", () => {
  raise new Error("static.app.DOMContentLoaded is not implemented yet");
});
