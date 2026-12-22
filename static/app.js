const EVAL_CAP_CP = 600; // clamp the graph's y-axis; mate/eval_cp=null plots as a cap in the mating side's favor

const CLASSIFICATION_LABEL = {
  Good: "Yaxshi",
  Brilliant: "Ajoyib",
  Inaccuracy: "Noaniqlik",
  Mistake: "Xato",
  Blunder: "Jiddiy xato",
};

const OUTCOME_LABEL = { win: "G'alaba", loss: "Mag'lubiyat", draw: "Durang" };

function flagIcon(size = 14) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 16 16" fill="none" aria-hidden="true">
    <line x1="4" y1="1.5" x2="4" y2="14.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
    <path d="M4 2.2 L13 4.4 L4 7.2 Z" fill="currentColor" />
  </svg>`;
}

function moveKeyMarkup(move) {
  const flag = move.classification === "Blunder" ? `<span class="flag">${flagIcon()}</span>` : "";
  const dot = move.classification === "Blunder" ? "" : '<span class="move-key__mark"></span>';
  return `<span class="move-key" data-cls="${move.classification}">${dot}${flag}${CLASSIFICATION_LABEL[move.classification] ?? move.classification}</span>`;
}

function renderMoves(container, moves) {
  container.innerHTML = moves
    .map(
      (move) => `
    <div class="move-row">
      <span class="move-row__number">${move.move_number}.</span>
      <span class="move-row__san">${move.san}</span>
      ${moveKeyMarkup(move)}
    </div>`
    )
    .join("");
}

function renderTasks(container, tasks) {
  if (tasks.length === 0) {
    container.innerHTML = '<p class="task-empty">Bu partiyada jiddiy xato topilmadi.</p>';
    return;
  }
  container.innerHTML = tasks
    .map(
      (task, i) => `
    <div class="task-card">
      ${i === 0 ? `<span class="task-card__flag" style="color: var(--state-blunder)">${flagIcon(18)}</span>` : ""}
      <p class="task-card__text">${task}</p>
    </div>`
    )
    .join("");
}

const TICK_CLASSIFICATION_COLOR = {
  Inaccuracy: "var(--state-inaccuracy)",
  Mistake: "var(--state-mistake)",
  Blunder: "var(--state-blunder)",
  Brilliant: "var(--state-brilliant)",
};

function renderEvalGraph(container, moves) {
  // A row of ticks around the eval dial, not a line chart: each move is its own mark,
  // rising for White's advantage and falling for Black's, flagged moves in their ramp color.
  if (moves.length === 0) {
    container.innerHTML = "";
    return;
  }
  const halfHeight = 36;
  container.innerHTML = moves
    .map((move) => {
      const cp = move.eval_mate !== null ? (move.eval_mate >= 0 ? EVAL_CAP_CP : -EVAL_CAP_CP) : (move.eval_cp ?? 0);
      const clamped = Math.max(-EVAL_CAP_CP, Math.min(EVAL_CAP_CP, cp));
      const barHeight = Math.max(2, (Math.abs(clamped) / EVAL_CAP_CP) * halfHeight);
      const side = clamped >= 0 ? "bottom" : "top";
      const color = TICK_CLASSIFICATION_COLOR[move.classification] ?? "var(--brass)";
      return `<div class="eval-tick"><div class="eval-tick__bar" style="${side}: 50%; height: ${barHeight}px; background: ${color}"></div></div>`;
    })
    .join("");
}

function gameOutcomeFor(game, username) {
  const userIsWhite = game.white.toLowerCase() === username.toLowerCase();
  const userResult = userIsWhite ? game.white_result : game.black_result;
  const opponentResult = userIsWhite ? game.black_result : game.white_result;
  const opponent = userIsWhite ? game.black : game.white;
  const outcome = userResult === "win" ? "win" : opponentResult === "win" ? "loss" : "draw";
  return { opponent, outcome };
}

function renderGameList(container, games, username, onPick) {
  container.innerHTML = games
    .map((game, i) => {
      const { opponent, outcome } = gameOutcomeFor(game, username);
      const date = new Date(game.end_time * 1000).toISOString().slice(0, 10);
      return `
      <button type="button" class="game-row" data-index="${i}">
        <span class="game-row__opponent">vs ${opponent}</span>
        <span class="game-row__date">${date}</span>
        <span class="game-row__result" data-outcome="${outcome}">${OUTCOME_LABEL[outcome]}</span>
      </button>`;
    })
    .join("");
  container.querySelectorAll(".game-row").forEach((row) => {
    row.addEventListener("click", () => onPick(games[Number(row.dataset.index)]));
  });
}

const form = document.getElementById("analyze-form");
const knob = form.querySelector(".knob");
const statusEl = document.getElementById("status");
const gamePickerEl = document.getElementById("game-picker");
const gameListEl = document.getElementById("game-list");
const resultEl = document.getElementById("result");
const movesEl = document.getElementById("moves");
const tasksEl = document.getElementById("tasks");
const graphEl = document.getElementById("eval-graph");
const accuracyValueEl = document.getElementById("accuracy-value");
const accuracyLabelEl = document.getElementById("accuracy-label");
const evalValueEl = document.getElementById("eval-value");

function formatFinalEval(moves) {
  const last = moves[moves.length - 1];
  if (!last) return "—";
  // A delivered checkmate is the game's final score, not a mate-in-N forecast: eval_mate
  // there is just a ±1 sentinel for "already mated" (see analysis.py), never a real count.
  if (last.san.endsWith("#")) return last.eval_mate >= 0 ? "1–0" : "0–1";
  if (last.eval_mate !== null) return `M${last.eval_mate >= 0 ? "+" : ""}${last.eval_mate}`;
  const pawns = (last.eval_cp ?? 0) / 100;
  return `${pawns >= 0 ? "+" : ""}${pawns.toFixed(1)}`;
}

function setBusy(busy, message) {
  knob.disabled = busy;
  knob.classList.toggle("is-winding", busy);
  statusEl.textContent = message ?? "";
}

function showError(message) {
  statusEl.dataset.state = "error";
  statusEl.textContent = message;
}

async function runAnalysis(body) {
  gamePickerEl.hidden = true;
  resultEl.hidden = true;
  setBusy(true, "Soat yuguryapti — tahlil qilinmoqda...");

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();

    if (!response.ok) {
      showError(data.detail ?? "Xatolik yuz berdi.");
      return;
    }

    statusEl.textContent = "";
    accuracyValueEl.textContent = `${data.accuracy_pct}%`;
    accuracyLabelEl.textContent = data.accuracy_is_combined ? "Aniqlik (ikkala tomon)" : "Aniqlik";
    evalValueEl.textContent = formatFinalEval(data.moves);
    renderEvalGraph(graphEl, data.moves);
    renderMoves(movesEl, data.moves);
    renderTasks(tasksEl, data.tasks);
    resultEl.hidden = false;
  } catch (err) {
    showError("Server bilan bog'lanib bo'lmadi.");
  } finally {
    setBusy(false);
  }
}

async function showGamePicker(username) {
  resultEl.hidden = true;
  setBusy(true, "Partiyalar ro'yxati yuklanmoqda...");

  try {
    const response = await fetch(`/games?username=${encodeURIComponent(username)}`);
    const data = await response.json();

    if (!response.ok) {
      showError(data.detail ?? "Xatolik yuz berdi.");
      return;
    }

    statusEl.textContent = "";
    renderGameList(gameListEl, data.games, username, (game) => runAnalysis({ username, pgn: game.pgn }));
    gamePickerEl.hidden = false;
  } catch (err) {
    showError("Server bilan bog'lanib bo'lmadi.");
  } finally {
    setBusy(false);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  statusEl.removeAttribute("data-state");

  const username = document.getElementById("username").value.trim();
  const pgn = document.getElementById("pgn").value.trim();
  if (!username && !pgn) {
    showError("Chess.com username yoki PGN kiriting.");
    return;
  }

  // A pasted PGN is analyzed right away; a bare username offers a game to pick first.
  if (pgn) {
    runAnalysis(username ? { username, pgn } : { pgn });
  } else {
    showGamePicker(username);
  }
});
