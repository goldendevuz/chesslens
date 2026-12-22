from fastapi.testclient import TestClient
from app.main import app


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
