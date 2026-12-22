from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.analysis import analyze_game
from app.chess_com import (
    InvalidPgnError,
    NoGamesFoundError,
    PlayerNotFoundError,
    fetch_latest_game,
    parse_pgn,
)
from app.coach import generate_tasks
from app.schemas import AnalyzeRequest, AnalyzeResponse

app = FastAPI(title="LumiChess")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse("static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        pgn_text = fetch_latest_game(request.username) if request.username else request.pgn
        game = parse_pgn(pgn_text)
    except (PlayerNotFoundError, NoGamesFoundError, InvalidPgnError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    moves = analyze_game(game, depth=12)
    tasks = generate_tasks(moves)
    return AnalyzeResponse(moves=moves, tasks=tasks)
