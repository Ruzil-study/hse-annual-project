import os
from secrets import token_hex

import pytest
from fastapi.testclient import TestClient

from app.db import get_engine
from app.main import app


W = {"ProductCD": "W", "TransactionAmt": 59, "C1": 2, "C13": 0,
     "missing_count": 264, "card6": "debit", "D1": 0}
C = {"ProductCD": "C", "TransactionAmt": 28.035, "C1": 5, "C13": 2, "missing_count": 87,
     "card6": "credit", "DeviceType": "desktop", "D1": 0, "D15": 21, "V257": 3}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("ADMIN_PASSWORD", token_hex(16))
    monkeypatch.setenv("JWT_SECRET", token_hex(32))
    with TestClient(app) as client:
        yield client
    get_engine().dispose()
    get_engine.cache_clear()


def test_info(client):
    response = client.get("/info")
    assert response.status_code == 200
    assert "75" in response.json()["model"]
    assert client.get("/health").json() == {"status": "ok"}


def test_invalid_transaction(client):
    response = client.post("/forward", json={**W, "TransactionAmt": -1})
    assert response.status_code == 422
    assert client.post("/forward", json={**W, "missing_count": 433}).status_code == 422
    assert client.get("/history").json() == []


def test_delete_requires_token(client):
    client.post("/forward", json=W)
    assert client.delete("/history").status_code == 401
    assert client.delete("/history", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.post("/token", data={"username": "admin", "password": "wrong"}).status_code == 401

    login = client.post("/token", data={"username": "admin", "password": os.environ["ADMIN_PASSWORD"]})
    assert login.status_code == 200
    headers = {"Authorization": "Bearer " + login.json()["access_token"]}
    assert client.delete("/history", headers=headers).json() == {"deleted": 1}
    assert client.get("/history").json() == []


def test_forward_and_history(client):
    first = client.post("/forward", json=W)
    second = client.post("/forward", json=C)
    assert first.status_code == second.status_code == 201
    assert first.json()["fraud_score"] == 0.08
    assert second.json()["fraud_score"] == 0.64
    assert client.get("/history?limit=1").json() == [second.json()]
    assert client.get("/history?limit=1&offset=1").json() == [first.json()]
    assert client.get("/history?product=W").json() == [first.json()]
