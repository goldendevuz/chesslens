import shutil
from dataclasses import dataclass

import chess
import chess.engine
import chess.pgn

MATE_SCORE_CP = 100_000


class StockfishNotFoundError(Exception):
    pass


class UnsupportedVariantError(Exception):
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
    loss_cp: int = 0


def _white_pov_cp(score: chess.engine.PovScore) -> tuple[int | None, int | None]:
    """(eval_cp, eval_mate) from White's perspective, for consistent display/graphing."""
    pov = score.pov(chess.WHITE)
    if pov.is_mate():
        return None, pov.mate()
    return pov.score(), None


def _mover_score_cp(score: chess.engine.PovScore, mover: chess.Color) -> int:
    """Centipawn score from the mover's perspective, used only for loss detection."""
    pov = score.pov(mover)
    if pov.is_mate():
        mate = pov.mate()
        return -MATE_SCORE_CP if mate is not None and mate < 0 else MATE_SCORE_CP
    return pov.score()


def _classify(loss_cp: int, *, delivered_mate: bool, matched_top_move: bool) -> str:
    if delivered_mate:
        return "Brilliant" if not matched_top_move else "Good"
    if loss_cp >= 300:
        return "Blunder"
    if loss_cp >= 100:
        return "Mistake"
    if loss_cp >= 50:
        return "Inaccuracy"
    if loss_cp <= 0:
        return "Brilliant" if not matched_top_move else "Good"
    return "Good"


def compute_accuracy_pct(moves: list[MoveAnalysis]) -> int:
    """Share of moves classified Good or Brilliant, as a headline percentage."""
    if not moves:
        return 100
    accurate = sum(1 for m in moves if m.classification in ("Good", "Brilliant"))
    return round(100 * accurate / len(moves))


def analyze_game(game: chess.pgn.Game, *, depth: int = 18) -> list[MoveAnalysis]:
    variant = game.headers.get("Variant", "Standard")
    if variant.lower() not in ("standard", "chess960"):
        raise UnsupportedVariantError(f"unsupported chess variant: {variant}")

    moves = list(game.mainline_moves())
    if not moves:
        return []

    engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    try:
        results: list[MoveAnalysis] = []
        board = game.board()
        limit = chess.engine.Limit(depth=depth)

        for ply, move in enumerate(moves, start=1):
            mover = board.turn
            info_before = engine.analyse(board, limit)
            score_before = _mover_score_cp(info_before["score"], mover)
            top_move = info_before.get("pv", [None])[0]

            san = board.san(move)
            board.push(move)
            delivered_mate = board.is_checkmate()

            if delivered_mate:
                # shortcut: mate(0) has no sign, so encode "mate already delivered" as
                # +1/-1 from White's perspective instead of a true mate-in-N count.
                eval_cp, eval_mate = None, (1 if mover == chess.WHITE else -1)
                loss_cp = 0
            else:
                info_after = engine.analyse(board, limit)
                score_after = _mover_score_cp(info_after["score"], mover)
                loss_cp = max(0, score_before - score_after)
                eval_cp, eval_mate = _white_pov_cp(info_after["score"])

            results.append(
                MoveAnalysis(
                    move_number=(ply + 1) // 2,
                    san=san,
                    eval_cp=eval_cp,
                    eval_mate=eval_mate,
                    classification=_classify(
                        loss_cp, delivered_mate=delivered_mate, matched_top_move=(move == top_move)
                    ),
                    loss_cp=loss_cp,
                )
            )
        return results
    finally:
        engine.quit()
