document.getElementById("analyze-form").addEventListener("submit", async (event) => {
  event.preventDefault();

  const errorEl = document.getElementById("error");
  const movesEl = document.getElementById("moves");
  const tasksEl = document.getElementById("tasks");
  errorEl.textContent = "";
  movesEl.innerHTML = "";
  tasksEl.innerHTML = "";

  const username = document.getElementById("username").value.trim();
  const pgn = document.getElementById("pgn").value.trim();
  const body = username ? { username } : { pgn };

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
