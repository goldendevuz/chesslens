import io

import chess.pgn
import pytest

from app.analysis import MoveAnalysis, UnsupportedVariantError, analyze_game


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


def test_analyze_game_rejects_unsupported_variant():
    pgn = '[Variant "Crazyhouse"]\n\n1. e4 e5 *'
    game = chess.pgn.read_game(io.StringIO(pgn))
    with pytest.raises(UnsupportedVariantError):
        analyze_game(game, depth=6)
