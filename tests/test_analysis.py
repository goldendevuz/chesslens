import io

import chess.pgn
import pytest

from app.analysis import MoveAnalysis, UnsupportedVariantError, analyze_game, compute_accuracy_pct


def test_analyze_game_returns_one_entry_per_ply():
    game = chess.pgn.read_game(io.StringIO("1. e4 e5 2. Nf3 Nc6 *"))
    result = analyze_game(game, depth=6)
    assert len(result) == 4
    assert all(isinstance(r, MoveAnalysis) for r in result)


def test_analyze_game_classifies_an_obvious_blunder():
    pgn = "1. e4 e5 2. Qh5 Nc6 3. Qxf7 *"
    game = chess.pgn.read_game(io.StringIO(pgn))
    result = analyze_game(game, depth=6)
    assert result[-1].classification in ("Mistake", "Blunder")


def test_analyze_game_handles_zero_move_game():
    game = chess.pgn.read_game(io.StringIO("*"))
    assert analyze_game(game, depth=6) == []


def test_analyze_game_scholars_mate_is_not_a_blunder():
    pgn = "1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# *"
    game = chess.pgn.read_game(io.StringIO(pgn))
    result = analyze_game(game, depth=6)
    assert result[-1].classification not in ("Mistake", "Blunder")


def test_analyze_game_move_number_pairs_white_and_black_plies():
    game = chess.pgn.read_game(io.StringIO("1. e4 e5 2. Nf3 Nc6 *"))
    result = analyze_game(game, depth=6)
    assert [m.move_number for m in result] == [1, 1, 2, 2]


def test_compute_accuracy_pct_counts_good_and_brilliant_as_accurate():
    moves = [
        MoveAnalysis(1, "e4", 10, None, "Good"),
        MoveAnalysis(1, "e5", 10, None, "Brilliant"),
        MoveAnalysis(2, "Nf3", 10, None, "Mistake"),
        MoveAnalysis(2, "Nc6", 10, None, "Blunder"),
    ]
    assert compute_accuracy_pct(moves) == 50


def test_compute_accuracy_pct_empty_moves_is_100():
    assert compute_accuracy_pct([]) == 100


def test_analyze_game_rejects_unsupported_variant():
    pgn = '[Variant "Crazyhouse"]\n\n1. e4 e5 *'
    game = chess.pgn.read_game(io.StringIO(pgn))
    with pytest.raises(UnsupportedVariantError):
        analyze_game(game, depth=6)
