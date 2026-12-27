from datetime import UTC, datetime, timedelta

import jwt
import pytest

SECRET = "test-secret-with-at-least-32-characters"


def make_token(secret=SECRET, **payload):
    return jwt.encode(payload, secret, algorithm="HS256")


def test_login_returns_token_with_user_and_expiration(client):
    response = client.post(
        "/auth/login", json={"username": "tester", "password": "test-password"}
    )

    assert response.status_code == 200
    payload = jwt.decode(
        response.json()["access_token"], SECRET, algorithms=["HS256"]
    )
    assert payload["sub"] == "tester"
    assert payload["exp"] > datetime.now(UTC).timestamp()


def test_login_rejects_wrong_password(client):
    response = client.post(
        "/auth/login", json={"username": "tester", "password": "wrong"}
    )

    assert response.status_code == 401


@pytest.mark.parametrize("case", ["missing", "garbage", "signature", "expired", "no_exp"])
def test_invalid_token_gives_401_and_keeps_data(client, case):
    future = datetime.now(UTC) + timedelta(minutes=5)
    past = datetime.now(UTC) - timedelta(minutes=5)
    tokens = {
        "missing": None,
        "garbage": "not-a-token",
        "signature": make_token("another-secret-with-32-characters!!", sub="tester", exp=future),
        "expired": make_token(sub="tester", exp=past),
        "no_exp": make_token(sub="tester"),
    }
    token = tokens[case]
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    response = client.delete("/experiments/1", headers=headers)

    assert response.status_code == 401
    assert client.get("/experiments/1").status_code == 200
