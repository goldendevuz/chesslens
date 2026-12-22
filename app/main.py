from pathlib import Path

import chess
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.analysis import MoveAnalysis, UnsupportedVariantError, analyze_game
from app.chess_com import (
    ChessComUpstreamError,
    InvalidPgnError,
    NoGamesFoundError,
    PlayerNotFoundError,
    fetch_latest_game,
    parse_pgn,
)
from app.coach import generate_tasks
from app.schemas import AnalyzeRequest, AnalyzeResponse

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="ChessLens")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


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


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        pgn_text = fetch_latest_game(request.username) if request.username else request.pgn
        game = parse_pgn(pgn_text)
    except (PlayerNotFoundError, NoGamesFoundError, InvalidPgnError, ChessComUpstreamError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        moves = analyze_game(game, depth=12)
    except UnsupportedVariantError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    tasks_source = moves
    if request.username:
        user_color = _user_color(game, request.username)
        if user_color is not None:
            tasks_source = _moves_by_user(moves, user_color)

    tasks = generate_tasks(tasks_source)
    return AnalyzeResponse(moves=moves, tasks=tasks)
