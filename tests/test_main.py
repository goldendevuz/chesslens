from fastapi.testclient import TestClient

from app.analysis import MoveAnalysis
from app.main import app


def test_index_cache_busts_static_assets_with_a_version_query_string():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    body = response.text
    assert "/static/css/style.css?v=" in body
    assert "/static/app.js?v=" in body


def test_health_check():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_with_pgn_returns_moves_and_tasks():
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


def test_analyze_tasks_only_cover_the_requested_username_side(monkeypatch):
    pgn = '[White "alice"]\n[Black "bob"]\n\n1. e4 e5 2. Nf3 Nc6 *'
    fake_moves = [
        MoveAnalysis(1, "e4", 10, None, "Good"),  # white, ply 1
        MoveAnalysis(1, "e5", 10, None, "Blunder"),  # black, ply 2
        MoveAnalysis(2, "Nf3", 10, None, "Good"),  # white, ply 3
        MoveAnalysis(2, "Nc6", 10, None, "Good"),  # black, ply 4
    ]
    monkeypatch.setattr("app.main.fetch_latest_game", lambda username: pgn)
    monkeypatch.setattr("app.main.analyze_game", lambda game, depth: fake_moves)
    client = TestClient(app)

    alice_response = client.post("/analyze", json={"username": "alice"}).json()
    bob_response = client.post("/analyze", json={"username": "bob"}).json()

    assert alice_response["tasks"] == []
    assert bob_response["tasks"] != []
    assert alice_response["accuracy_pct"] == 100
    assert bob_response["accuracy_pct"] == 50


def test_analyze_accuracy_is_combined_when_no_username_given():
    response = TestClient(app).post("/analyze", json={"pgn": "1. e4 e5 2. Nf3 Nc6 *"})
    assert response.json()["accuracy_is_combined"] is True


def test_analyze_accuracy_is_not_combined_when_username_matches_a_player(monkeypatch):
    pgn = '[White "alice"]\n[Black "bob"]\n\n1. e4 e5 2. Nf3 Nc6 *'
    monkeypatch.setattr("app.main.fetch_latest_game", lambda username: pgn)
    response = TestClient(app).post("/analyze", json={"username": "alice"})
    assert response.json()["accuracy_is_combined"] is False


def test_analyze_with_both_username_and_pgn_uses_the_given_pgn_not_the_latest_game(monkeypatch):
    pgn = '[White "alice"]\n[Black "bob"]\n\n1. e4 e5 2. Nf3 Nc6 *'
    fake_moves = [
        MoveAnalysis(1, "e4", 10, None, "Good"),
        MoveAnalysis(1, "e5", 10, None, "Blunder"),
        MoveAnalysis(2, "Nf3", 10, None, "Good"),
        MoveAnalysis(2, "Nc6", 10, None, "Good"),
    ]

    def fail_if_called(username):
        raise AssertionError("should not re-fetch chess.com when a pgn was given")

    monkeypatch.setattr("app.main.fetch_latest_game", fail_if_called)
    monkeypatch.setattr("app.main.analyze_game", lambda game, depth: fake_moves)
    client = TestClient(app)

    response = client.post("/analyze", json={"username": "bob", "pgn": pgn})
    assert response.status_code == 200
    assert response.json()["tasks"] != []


def test_games_endpoint_returns_recent_games_for_a_username(monkeypatch):
    monkeypatch.setattr(
        "app.main.fetch_recent_games",
        lambda username, limit=15: [
            {
                "url": "https://www.chess.com/game/live/1",
                "end_time": 100,
                "pgn": "1. e4 e5 *",
                "white": username,
                "black": "opponent",
                "white_result": "win",
                "black_result": "checkmated",
            }
        ],
    )
    client = TestClient(app)
    response = client.get("/games", params={"username": "someuser"})
    assert response.status_code == 200
    assert response.json()["games"][0]["white"] == "someuser"


def test_games_endpoint_returns_400_for_unknown_player(monkeypatch):
    from app.chess_com import PlayerNotFoundError

    def raise_not_found(username, limit=15):
        raise PlayerNotFoundError("nope")

    monkeypatch.setattr("app.main.fetch_recent_games", raise_not_found)
    client = TestClient(app)
    response = client.get("/games", params={"username": "ghost"})
    assert response.status_code == 400
