import shutil
from dataclasses import dataclass

import chess
import chess.engine
import chess.pgn


class StockfishNotFoundError(Exception):
    pass


STOCKFISH_PATH = shutil.which("stockfish")
if STOCKFISH_PATH is None:
    raise StockfishNotFoundError(
        "stockfish binary not found on PATH; install it (e.g. into .venv/bin) before starting the app"
    )


@dataclass
class MoveAnalysis:
    move_number: int
    san: str
    eval_cp: int | None
    eval_mate: int | None
    classification: str


def _score_cp(score: chess.engine.PovScore, turn: chess.Color) -> int:
    """Centipawn score from the given side's perspective, mate scores clamped to a large value."""
    pov = score.pov(turn)
    if pov.is_mate():
        mate = pov.mate()
        return 100_000 if mate and mate > 0 else -100_000
    return pov.score()


def _classify(loss_cp: int) -> str:
    if loss_cp >= 300:
        return "Blunder"
    if loss_cp >= 100:
        return "Mistake"
    if loss_cp >= 50:
        return "Inaccuracy"
    if loss_cp <= 0:
        return "Brilliant"
    return "Good"


def analyze_game(game: chess.pgn.Game, *, depth: int = 18) -> list[MoveAnalysis]:
    moves = list(game.mainline_moves())
    if not moves:
        return []

    engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    try:
        results: list[MoveAnalysis] = []
        board = game.board()
        limit = chess.engine.Limit(depth=depth)

        for move_index, move in enumerate(moves, start=1):
            mover = board.turn
            info_before = engine.analyse(board, limit)
            score_before = _score_cp(info_before["score"], mover)

            san = board.san(move)
            board.push(move)

            info_after = engine.analyse(board, limit)
            score_after = _score_cp(info_after["score"], mover)

            loss_cp = max(0, score_before - score_after)
            pov_after = info_after["score"].pov(mover)

            results.append(
                MoveAnalysis(
                    move_number=move_index,
                    san=san,
                    eval_cp=None if pov_after.is_mate() else pov_after.score(),
                    eval_mate=pov_after.mate() if pov_after.is_mate() else None,
                    classification=_classify(loss_cp),
                )
            )
        return results
    finally:
        engine.quit()
