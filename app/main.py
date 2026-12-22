from pathlib import Path

import chess
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.analysis import MoveAnalysis, UnsupportedVariantError, analyze_game, compute_accuracy_pct
from app.chess_com import (
    ChessComUpstreamError,
    InvalidPgnError,
    NoGamesFoundError,
    PlayerNotFoundError,
    fetch_latest_game,
    fetch_recent_games,
    parse_pgn,
)
from app.coach import generate_tasks
from app.schemas import AnalyzeRequest, AnalyzeResponse, GamesResponse

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="ChessLens")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    # Query-string cache-busting beats relying on the CDN to honor a redeploy: a changed
    # file gets a new URL, so a stale edge cache can never shadow it.
    html = (STATIC_DIR / "index.html").read_text()
    css_version = int((STATIC_DIR / "css" / "style.css").stat().st_mtime)
    js_version = int((STATIC_DIR / "app.js").stat().st_mtime)
    html = html.replace(
        '/static/css/style.css"', f'/static/css/style.css?v={css_version}"'
    )
    html = html.replace('/static/app.js"', f'/static/app.js?v={js_version}"')
    return html


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _user_color(game, username: str) -> chess.Color | None:
    """Which side `username` played in `game`, or None if it can't be determined."""
    username_lower = username.strip().lower()
    if game.headers.get("White", "").strip().lower() == username_lower:
        return chess.WHITE
    if game.headers.get("Black", "").strip().lower() == username_lower:
        return chess.BLACK
    return None


def _moves_by_user(moves: list[MoveAnalysis], user_color: chess.Color) -> list[MoveAnalysis]:
    # move_number pairs White+Black plies; ply parity in analyze_game's enumeration
    # is reconstructed here as: White plies are the 1st of each pair, odd overall index.
    is_white_ply = user_color == chess.WHITE
    return [m for i, m in enumerate(moves) if (i % 2 == 0) == is_white_ply]


@app.get("/games", response_model=GamesResponse)
def games(username: str) -> GamesResponse:
    try:
        return GamesResponse(games=fetch_recent_games(username))
    except (PlayerNotFoundError, NoGamesFoundError, ChessComUpstreamError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        # An explicit pgn (e.g. a game the user picked from /games) always wins over
        # re-fetching chess.com's latest game, even when a username is also given.
        pgn_text = request.pgn if request.pgn else fetch_latest_game(request.username)
        game = parse_pgn(pgn_text)
    except (PlayerNotFoundError, NoGamesFoundError, InvalidPgnError, ChessComUpstreamError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        moves = analyze_game(game, depth=12)
    except UnsupportedVariantError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    tasks_source = moves
    user_color = None
    if request.username:
        user_color = _user_color(game, request.username)
        if user_color is not None:
            tasks_source = _moves_by_user(moves, user_color)

    tasks = generate_tasks(tasks_source)
    accuracy_pct = compute_accuracy_pct(tasks_source)
    return AnalyzeResponse(
        moves=moves,
        tasks=tasks,
        accuracy_pct=accuracy_pct,
        accuracy_is_combined=user_color is None,
    )
