const EVAL_CAP_CP = 600; // clamp the graph's y-axis; mate/eval_cp=null plots as a cap in the mating side's favor

const CLASSIFICATION_LABEL = {
  Good: "Yaxshi",
  Brilliant: "Ajoyib",
  Inaccuracy: "Noaniqlik",
  Mistake: "Xato",
  Blunder: "Jiddiy xato",
};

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
      (task) => `
    <div class="task-card">
      <span class="task-card__flag" style="color: var(--state-blunder)">${flagIcon(18)}</span>
      <p class="task-card__text">${task}</p>
    </div>`
    )
    .join("");
}

function renderEvalGraph(svg, moves) {
  if (moves.length === 0) {
    svg.innerHTML = "";
    return;
  }
  const width = 400;
  const height = 72;
  const toY = (move) => {
    const cp = move.eval_mate !== null ? (move.eval_mate >= 0 ? EVAL_CAP_CP : -EVAL_CAP_CP) : move.eval_cp;
    const clamped = Math.max(-EVAL_CAP_CP, Math.min(EVAL_CAP_CP, cp ?? 0));
    return height / 2 - (clamped / EVAL_CAP_CP) * (height / 2);
  };
  const points = moves
    .map((move, i) => `${(i / (moves.length - 1 || 1)) * width},${toY(move)}`)
    .join(" ");
  svg.innerHTML = `
    <line x1="0" y1="${height / 2}" x2="${width}" y2="${height / 2}" stroke="var(--dial-border)" stroke-width="1.5" />
    <polyline points="${points}" fill="none" stroke="var(--brass)" stroke-width="2" stroke-linejoin="round" />
  `;
}

const form = document.getElementById("analyze-form");
const knob = form.querySelector(".knob");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const movesEl = document.getElementById("moves");
const tasksEl = document.getElementById("tasks");
const graphEl = document.getElementById("eval-graph");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  statusEl.textContent = "";
  statusEl.removeAttribute("data-state");
  resultEl.hidden = true;

  const username = document.getElementById("username").value.trim();
  const pgn = document.getElementById("pgn").value.trim();
  if (!username && !pgn) {
    statusEl.dataset.state = "error";
    statusEl.textContent = "Chess.com username yoki PGN kiriting.";
    return;
  }
  // PGN takes priority when both are filled, since it's the more specific input.
  const body = pgn ? { pgn } : { username };

  knob.disabled = true;
  knob.classList.add("is-winding");
  statusEl.textContent = "Soat yuguryapti — tahlil qilinmoqda...";

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();

    if (!response.ok) {
      statusEl.dataset.state = "error";
      statusEl.textContent = data.detail ?? "Xatolik yuz berdi.";
      return;
    }

    statusEl.textContent = "";
    renderEvalGraph(graphEl, data.moves);
    renderMoves(movesEl, data.moves);
    renderTasks(tasksEl, data.tasks);
    resultEl.hidden = false;
  } catch (err) {
    statusEl.dataset.state = "error";
    statusEl.textContent = "Server bilan bog'lanib bo'lmadi.";
  } finally {
    knob.disabled = false;
    knob.classList.remove("is-winding");
  }
});
