# ChessLens MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a web-only MVP that takes one chess.com game (by username or pasted PGN), runs a deep Stockfish analysis, and returns up to 3 rule-based coaching tasks on a single page.

**Architecture:** FastAPI backend (matches the team's existing Python/uv stack) with three internal modules — a chess.com client, a Stockfish analysis engine, and a rule-based coach — wired together behind one `/analyze` endpoint. A minimal static HTML/JS page calls that endpoint and renders the result. No database, no auth, no background jobs: single synchronous request/response per analysis.

**Tech Stack:** Python 3.12, FastAPI, uv, `python-chess` (PGN parsing + UCI driver), Stockfish binary (system package, invoked via UCI), `httpx` for the chess.com Public Data API, `pytest`. Frontend: plain HTML + vanilla JS (no framework) served as static files by FastAPI.

**Spec:** [docs/superpowers/specs/2026-12-22-chesslens-mvp.md](../specs/2026-12-22-chesslens-mvp.md)

## Global Constraints

- Web only, desktop browser. No mobile app, no mobile-specific layout work.
- Only chess.com's public Data API (`api.chess.com/pub/...`, no key) or user-pasted PGN/link — no scraping.
- Zero paid external calls. Stockfish runs locally on the existing server.
- Coaching tasks returned to the user: **at most 3**, always.
- The coach's task-generation call site must be a single function so an LLM layer (OmniRoute, BYOK) can later replace it without touching the analysis or API layers — but that layer is NOT implemented in this plan.

## Review Focus

- **No games found for a username** (private profile, typo, no games this month): the API must return a clear error, not a 500 or an empty-games crash.
- **Invalid or truncated PGN pasted** (user mistypes or pastes a FEN by mistake): parsing must fail with a 4xx error and message, not an unhandled exception.
- **A finished game with zero moves, or a game that ended by resignation on move 1**: analysis and task generation must handle "no meaningful moves to classify" without dividing by zero or returning an empty-but-200 response that looks like a bug.
- **Stockfish binary missing or not on PATH at startup**: the app should fail fast with a readable startup error, not accept requests that then hang or 500 on first analysis.
- **A drawn or very short game with no blunders at all**: the coach must return 0 tasks gracefully (not force 3 fabricated ones), since "≤3" allows fewer.

---

## File Structure

```
chesslens/
  pyproject.toml
  app/
    __init__.py
    main.py              # FastAPI app, static file mount, /analyze route
    chess_com.py          # fetch last game by username; fetch/parse pasted PGN
    analysis.py           # Stockfish driver: per-move eval + classification
    coach.py              # rule-based task generator (≤3 tasks)
    schemas.py            # pydantic request/response models
  static/
    index.html             # single page: form + results rendering
    app.js                 # fetch('/analyze'), render eval/moves/tasks
  tests/
    test_chess_com.py
    test_analysis.py
    test_coach.py
    test_main.py
```

---

### Task 1: Project scaffold

**Files:**
- Create: `pyproject.toml`
- Create: `app/__init__.py`
- Create: `app/main.py`
- Test: `tests/test_main.py`

**Interfaces:**
- Produces: `app.main:app` — the FastAPI instance later tasks add routes to.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_main.py
from fastapi.testclient import TestClient
from app.main import app

def test_health_check():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_main.py -v`
Expected: FAIL (`ModuleNotFoundError: No module named 'app'` or import error — nothing exists yet)

- [ ] **Step 3: Create `pyproject.toml`** with project name `chesslens`, Python `>=3.12`, dependencies `fastapi`, `uvicorn`, `python-chess`, `httpx`; dev dependency `pytest`. Create `app/__init__.py` (empty). Implement `app/main.py` with a FastAPI app instance and a `GET /health` route returning `{"status": "ok"}`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv sync && uv run pytest tests/test_main.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml app/ tests/test_main.py
git commit -m "feat: project scaffold with health check"
```

---

### Task 2: Chess.com client — fetch by username

**Files:**
- Create: `app/chess_com.py`
- Create: `app/schemas.py`
- Test: `tests/test_chess_com.py`

**Interfaces:**
- Consumes: nothing from earlier tasks.
- Produces: `fetch_latest_game(username: str) -> str` — returns the PGN text (`str`) of the user's most recently finished game, or raises `NoGamesFoundError` (defined in `app/chess_com.py`) if the user has no games in the current or previous month, or `PlayerNotFoundError` if the chess.com API returns 404 for the username.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_chess_com.py
import httpx
import pytest
from app.chess_com import fetch_latest_game, NoGamesFoundError, PlayerNotFoundError

def test_fetch_latest_game_returns_pgn_of_most_recent_game(monkeypatch):
    def fake_get(url, *args, **kwargs):
        if "archives" in url:
            return httpx.Response(200, json={"archives": ["https://api.chess.com/pub/player/x/games/2026/12"]})
        return httpx.Response(200, json={"games": [
            {"end_time": 100, "pgn": "1. e4 e5 OLD"},
            {"end_time": 200, "pgn": "1. d4 d5 NEW"},
        ]})
    monkeypatch.setattr(httpx, "get", fake_get)
    assert fetch_latest_game("someuser") == "1. d4 d5 NEW"

def test_fetch_latest_game_raises_when_no_archives(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(200, json={"archives": []}))
    with pytest.raises(NoGamesFoundError):
        fetch_latest_game("someuser")

def test_fetch_latest_game_raises_player_not_found(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(404))
    with pytest.raises(PlayerNotFoundError):
        fetch_latest_game("ghost")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_chess_com.py -v`
Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: Implement `fetch_latest_game(username: str) -> str` in `app/chess_com.py`**

Call `GET https://api.chess.com/pub/player/{username}/games/archives` (raise `PlayerNotFoundError` on 404); if `archives` is empty, raise `NoGamesFoundError`; otherwise `GET` the last archive URL, take the `games` list, pick the entry with the max `end_time`, return its `pgn` field. Define both exception classes in this file.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_chess_com.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/chess_com.py app/schemas.py tests/test_chess_com.py
git commit -m "feat: fetch latest game from chess.com public API"
```

---

### Task 3: PGN parsing (pasted PGN / link paste path)

**Files:**
- Modify: `app/chess_com.py`
- Test: `tests/test_chess_com.py`

**Interfaces:**
- Consumes: nothing new.
- Produces: `parse_pgn(pgn_text: str) -> chess.pgn.Game` — returns a parsed `python-chess` `Game` object, or raises `InvalidPgnError` (defined in `app/chess_com.py`) if the text has no parseable moves.

- [ ] **Step 1: Write the failing tests**

```python
def test_parse_pgn_returns_game_with_moves():
    game = parse_pgn("1. e4 e5 2. Nf3 Nc6 *")
    moves = list(game.mainline_moves())
    assert len(moves) == 4

def test_parse_pgn_raises_on_garbage_text():
    with pytest.raises(InvalidPgnError):
        parse_pgn("this is not a pgn at all !!!")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_chess_com.py -v`
Expected: FAIL (`ImportError: cannot import name 'parse_pgn'`)

- [ ] **Step 3: Implement `parse_pgn(pgn_text: str) -> chess.pgn.Game`**

Use `chess.pgn.read_game(io.StringIO(pgn_text))`. If the result is `None` or `list(game.mainline_moves())` is empty, raise `InvalidPgnError`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_chess_com.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/chess_com.py tests/test_chess_com.py
git commit -m "feat: parse pasted PGN text into a chess.pgn.Game"
```

---

### Task 4: Stockfish analysis engine

**Files:**
- Create: `app/analysis.py`
- Test: `tests/test_analysis.py`

**Interfaces:**
- Consumes: `chess.pgn.Game` (from Task 3's `parse_pgn`).
- Produces:
  - `MoveAnalysis` dataclass: `move_number: int`, `san: str`, `eval_cp: int | None` (centipawns, `None` if mate score), `eval_mate: int | None`, `classification: str` (one of `"Brilliant"`, `"Good"`, `"Inaccuracy"`, `"Mistake"`, `"Blunder"`).
  - `analyze_game(game: chess.pgn.Game, *, depth: int = 18) -> list[MoveAnalysis]` — one entry per ply.
  - `StockfishNotFoundError` — raised at import/engine-start time if the `stockfish` binary is not on `PATH`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_analysis.py
import chess.pgn, io
from app.analysis import analyze_game, MoveAnalysis

def test_analyze_game_returns_one_entry_per_ply():
    game = chess.pgn.read_game(io.StringIO("1. e4 e5 2. Nf3 Nc6 *"))
    result = analyze_game(game, depth=6)
    assert len(result) == 4
    assert all(isinstance(r, MoveAnalysis) for r in result)

def test_analyze_game_classifies_an_obvious_blunder():
    # Qxf7+?? style hanging-queen blunder PGN fixture
    pgn = "1. e4 e5 2. Qh5 Nc6 3. Qxf7 *"  # Qxf7 drops the queen for nothing useful
    game = chess.pgn.read_game(io.StringIO(pgn))
    result = analyze_game(game, depth=6)
    assert result[-1].classification in ("Mistake", "Blunder")

def test_analyze_game_handles_zero_move_game():
    game = chess.pgn.read_game(io.StringIO("*"))
    assert analyze_game(game, depth=6) == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_analysis.py -v`
Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: Implement `app/analysis.py`**

At module import, resolve the Stockfish binary path with `shutil.which("stockfish")`; raise `StockfishNotFoundError` immediately if `None`. In `analyze_game`, open one `chess.engine.SimpleEngine.popen_uci(path)` for the whole game (don't reopen per move), walk `game.mainline()`, and for each move: get the eval *before* the move (`engine.analyse(board, chess.engine.Limit(depth=depth))`) and *after* the move, compute the centipawn loss from the mover's perspective, then classify by fixed thresholds: `>=300` loss → `"Blunder"`, `>=100` → `"Mistake"`, `>=50` → `"Inaccuracy"`, else `"Good"` (reserve `"Brilliant"` for a loss `<=0` combined with a sacrifice heuristic — simplest: a loss `<=0` where the player's move was not the engine's own top choice but still kept eval advantage; implementer's reasonable choice here, since the spec doesn't pin the Brilliant rule exactly). Quit the engine in a `finally` block.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/analysis.py tests/test_analysis.py
git commit -m "feat: Stockfish move-by-move analysis and classification"
```

---

### Task 5: Rule-based coach (≤3 tasks)

**Files:**
- Create: `app/coach.py`
- Test: `tests/test_coach.py`

**Interfaces:**
- Consumes: `list[MoveAnalysis]` (from Task 4).
- Produces: `generate_tasks(moves: list[MoveAnalysis]) -> list[str]` — returns 0 to 3 short task strings. This is the single call site a future LLM layer replaces; nothing else may call Stockfish or chess.com directly to produce task text.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_coach.py
from app.analysis import MoveAnalysis
from app.coach import generate_tasks

def _m(n, cls):
    return MoveAnalysis(move_number=n, san="x", eval_cp=0, eval_mate=None, classification=cls)

def test_generate_tasks_returns_at_most_three():
    moves = [_m(i, "Blunder") for i in range(10)]
    assert len(generate_tasks(moves)) <= 3

def test_generate_tasks_returns_empty_for_clean_game():
    moves = [_m(i, "Good") for i in range(10)]
    assert generate_tasks(moves) == []

def test_generate_tasks_mentions_blunder_move_number():
    moves = [_m(1, "Good"), _m(7, "Blunder")]
    tasks = generate_tasks(moves)
    assert any("7" in t for t in tasks)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_coach.py -v`
Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: Implement `generate_tasks(moves: list[MoveAnalysis]) -> list[str]`**

Filter to moves classified `"Blunder"` or `"Mistake"`, sorted worst-first (Blunder before Mistake), take up to 3, and for each produce one plain-language task string naming its move number (e.g. `"7-yurishni qayta ko'rib chiqing: shu yurishdan keyin ustunlik qo'ldan ketdi."`). Return `[]` if there are none.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_coach.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/coach.py tests/test_coach.py
git commit -m "feat: rule-based coach generates up to 3 tasks from analysis"
```

---

### Task 6: `/analyze` endpoint wiring everything together

**Files:**
- Modify: `app/main.py`
- Modify: `app/schemas.py`
- Test: `tests/test_main.py`

**Interfaces:**
- Consumes: `fetch_latest_game`, `parse_pgn`, `PlayerNotFoundError`, `NoGamesFoundError`, `InvalidPgnError` (Task 2/3); `analyze_game`, `MoveAnalysis` (Task 4); `generate_tasks` (Task 5).
- Produces: `POST /analyze` — request body `{"username": str | None, "pgn": str | None}` (exactly one must be set), response `{"moves": [{"move_number": int, "san": str, "eval_cp": int | None, "eval_mate": int | None, "classification": str}], "tasks": [str]}`.

- [ ] **Step 1: Write the failing tests**

```python
def test_analyze_with_pgn_returns_moves_and_tasks(monkeypatch):
    client = TestClient(app)
    response = client.post("/analyze", json={"pgn": "1. e4 e5 2. Nf3 Nc6 *"})
    assert response.status_code == 200
    body = response.json()
    assert "moves" in body and "tasks" in body
    assert len(body["tasks"]) <= 3

def test_analyze_rejects_when_neither_username_nor_pgn_given():
    client = TestClient(app)
    response = client.post("/analyze", json={})
    assert response.status_code == 422

def test_analyze_returns_400_on_invalid_pgn():
    client = TestClient(app)
    response = client.post("/analyze", json={"pgn": "not a pgn !!!"})
    assert response.status_code == 400
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_main.py -v`
Expected: FAIL (404, no such route)

- [ ] **Step 3: Implement the route and request schema**

In `app/schemas.py`, add a pydantic `AnalyzeRequest` model with optional `username: str | None` and `pgn: str | None`, plus a validator requiring exactly one to be set. In `app/main.py`, add `POST /analyze`: if `username` set, call `fetch_latest_game` then `parse_pgn` on the result; if `pgn` set, call `parse_pgn` directly; catch `PlayerNotFoundError`/`NoGamesFoundError`/`InvalidPgnError` and return HTTP 400 with the error message; otherwise call `analyze_game`, then `generate_tasks`, and return both as JSON (use a low `depth` like 12 for request-time latency — not pinned by the spec, implementer's choice).

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_main.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/main.py app/schemas.py tests/test_main.py
git commit -m "feat: /analyze endpoint ties chess.com, Stockfish and coach together"
```

---

### Task 7: Minimal static frontend

**Files:**
- Create: `static/index.html`
- Create: `static/app.js`
- Modify: `app/main.py`

**Interfaces:**
- Consumes: `POST /analyze` (Task 6) via `fetch()`.
- Produces: `GET /` serving `static/index.html` (mounted as a static directory).

- [ ] **Step 1: Mount static files in `app/main.py`**

Add `app.mount("/static", StaticFiles(directory="static"), name="static")` and a `GET /` route returning `FileResponse("static/index.html")`.

- [ ] **Step 2: Write `static/index.html`**

A form with a text input for username, a textarea for pasted PGN, a submit button, and empty containers for the eval/move list and the task list.

- [ ] **Step 3: Write `static/app.js`**

On submit, `POST` to `/analyze` with whichever of username/pgn is filled; on success render each move's SAN + classification in a list and each task string in a list; on a non-200 response render the server's error message in a visible error element.

- [ ] **Step 4: Manual verification**

Run: `uv run uvicorn app.main:app --reload`, open `http://localhost:8000/`, paste a short PGN (e.g. `1. e4 e5 2. Qh5 Nc6 3. Qxf7 *`), submit, confirm moves and at least one task render without a console error.

- [ ] **Step 5: Commit**

```bash
git add static/ app/main.py
git commit -m "feat: minimal static frontend for game analysis"
```

---

## Follow-up (explicitly out of this plan)

- Replace `generate_tasks`'s plain-string output with the offline→OmniRoute→BYOK LLM fallback chain described in the spec — the function signature in Task 5 is the seam for that.
- Username-based "auto-detect latest game" UX polish (auto-refresh, polling) and the chess.com-side launch affordance.
- Profile Report, Puzzles, Elo Maxing, community features.
