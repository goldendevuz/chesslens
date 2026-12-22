const EVAL_CAP_CP = 600; // clamp the graph's y-axis; mate/eval_cp=null plots as a cap in the mating side's favor

function renderEvalGraph(svg, moves) {
  if (moves.length === 0) return;
  const width = 400;
  const height = 80;
  const toY = (move) => {
    const cp = move.eval_mate !== null ? (move.eval_mate >= 0 ? EVAL_CAP_CP : -EVAL_CAP_CP) : move.eval_cp;
    const clamped = Math.max(-EVAL_CAP_CP, Math.min(EVAL_CAP_CP, cp ?? 0));
    return height / 2 - (clamped / EVAL_CAP_CP) * (height / 2);
  };
  const points = moves
    .map((move, i) => `${(i / (moves.length - 1 || 1)) * width},${toY(move)}`)
    .join(" ");
  svg.innerHTML = `
    <line x1="0" y1="${height / 2}" x2="${width}" y2="${height / 2}" stroke="#ccc" stroke-width="1" />
    <polyline points="${points}" fill="none" stroke="#333" stroke-width="2" />
  `;
}

document.getElementById("analyze-form").addEventListener("submit", async (event) => {
  event.preventDefault();

  const errorEl = document.getElementById("error");
  const movesEl = document.getElementById("moves");
  const tasksEl = document.getElementById("tasks");
  const graphEl = document.getElementById("eval-graph");
  errorEl.textContent = "";
  movesEl.innerHTML = "";
  tasksEl.innerHTML = "";
  graphEl.innerHTML = "";

  const username = document.getElementById("username").value.trim();
  const pgn = document.getElementById("pgn").value.trim();
  // PGN takes priority when both are filled, since it's the more specific input.
  const body = pgn ? { pgn } : { username };

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();

    if (!response.ok) {
      errorEl.textContent = data.detail ?? "Xatolik yuz berdi.";
      return;
    }

    for (const move of data.moves) {
      const div = document.createElement("div");
      div.className = "move";
      div.textContent = `${move.move_number}. ${move.san} — ${move.classification}`;
      movesEl.appendChild(div);
    }

    renderEvalGraph(graphEl, data.moves);

    if (data.tasks.length === 0) {
      tasksEl.textContent = "Bu partiyada jiddiy xato topilmadi.";
    }
    for (const task of data.tasks) {
      const div = document.createElement("div");
      div.className = "task";
      div.textContent = task;
      tasksEl.appendChild(div);
    }
  } catch (err) {
    errorEl.textContent = "Server bilan bog'lanib bo'lmadi.";
  }
});
