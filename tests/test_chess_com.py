import httpx
import pytest

from app.chess_com import (
    InvalidPgnError,
    NoGamesFoundError,
    PlayerNotFoundError,
    fetch_latest_game,
    parse_pgn,
)


def test_fetch_latest_game_returns_pgn_of_most_recent_game(monkeypatch):
    def fake_get(url, *args, **kwargs):
        if "archives" in url:
            return httpx.Response(200, json={"archives": ["https://api.chess.com/pub/player/x/games/2026/12"]})
        return httpx.Response(
            200,
            json={
                "games": [
                    {"end_time": 100, "pgn": "1. e4 e5 OLD"},
                    {"end_time": 200, "pgn": "1. d4 d5 NEW"},
                ]
            },
        )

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


def test_parse_pgn_returns_game_with_moves():
    game = parse_pgn("1. e4 e5 2. Nf3 Nc6 *")
    moves = list(game.mainline_moves())
    assert len(moves) == 4


def test_parse_pgn_raises_on_garbage_text():
    with pytest.raises(InvalidPgnError):
        parse_pgn("this is not a pgn at all !!!")
