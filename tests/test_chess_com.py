import httpx
import pytest

from app.chess_com import (
    ChessComUpstreamError,
    InvalidPgnError,
    NoGamesFoundError,
    PlayerNotFoundError,
    fetch_latest_game,
    fetch_recent_games,
    parse_pgn,
)


def test_fetch_latest_game_sends_a_descriptive_user_agent(monkeypatch):
    seen_headers = {}

    def fake_get(url, *args, **kwargs):
        seen_headers.update(kwargs.get("headers") or {})
        if "archives" in url:
            return httpx.Response(200, json={"archives": []})
        return httpx.Response(200, json={"games": []})

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(NoGamesFoundError):
        fetch_latest_game("someuser")
    assert "ChessLens" in seen_headers.get("User-Agent", "")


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


def test_parse_pgn_raises_on_illegal_move():
    with pytest.raises(InvalidPgnError):
        parse_pgn("1. e4 e4 *")


def test_fetch_latest_game_raises_upstream_error_on_non_404_failure(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(500))
    with pytest.raises(ChessComUpstreamError):
        fetch_latest_game("someuser")


def test_fetch_latest_game_falls_back_to_earlier_month_when_latest_is_empty(monkeypatch):
    def fake_get(url, *args, **kwargs):
        if "archives" in url:
            return httpx.Response(
                200,
                json={"archives": ["https://api.chess.com/pub/.../11", "https://api.chess.com/pub/.../12"]},
            )
        if url.endswith("/12"):
            return httpx.Response(200, json={"games": []})
        return httpx.Response(200, json={"games": [{"end_time": 1, "pgn": "1. d4 d5 OLDER"}]})

    monkeypatch.setattr(httpx, "get", fake_get)
    assert fetch_latest_game("someuser") == "1. d4 d5 OLDER"


def _game(end_time, pgn, white="someuser", black="opponent"):
    return {
        "url": f"https://www.chess.com/game/live/{end_time}",
        "end_time": end_time,
        "pgn": pgn,
        "white": {"username": white, "result": "win"},
        "black": {"username": black, "result": "checkmated"},
    }


def test_fetch_recent_games_aggregates_across_archives_newest_first(monkeypatch):
    def fake_get(url, *args, **kwargs):
        if "archives" in url:
            return httpx.Response(200, json={"archives": ["https://.../11", "https://.../12"]})
        if url.endswith("/12"):
            return httpx.Response(200, json={"games": [_game(200, "NEWEST")]})
        return httpx.Response(200, json={"games": [_game(100, "OLDER")]})

    monkeypatch.setattr(httpx, "get", fake_get)
    games = fetch_recent_games("someuser")
    assert [g["pgn"] for g in games] == ["NEWEST", "OLDER"]


def test_fetch_recent_games_respects_limit(monkeypatch):
    many_games = {"games": [_game(i, f"G{i}") for i in range(20)]}
    monkeypatch.setattr(
        httpx,
        "get",
        lambda url, *a, **k: httpx.Response(200, json={"archives": ["https://.../12"]})
        if "archives" in url
        else httpx.Response(200, json=many_games),
    )
    assert len(fetch_recent_games("someuser", limit=5)) == 5


def test_fetch_recent_games_raises_player_not_found(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(404))
    with pytest.raises(PlayerNotFoundError):
        fetch_recent_games("ghost")


def test_fetch_recent_games_raises_when_no_games(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(200, json={"archives": []}))
    with pytest.raises(NoGamesFoundError):
        fetch_recent_games("someuser")
