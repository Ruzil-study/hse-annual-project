import json

import pytest

NEW_EXPERIMENT = {
    "name": "xgb_new",
    "dataset": "paysim",
    "algorithm": "xgboost",
    "params": {"max_depth": 8},
    "metrics": {
        "validation": {
            "pr_auc": 0.88,
            "roc_auc": 0.99,
            "recall_at_p90": 0.79,
            "recall_at_p50": 0.9,
        }
    },
}


def test_get_experiment_returns_config_and_metrics(client):
    response = client.get("/experiments/1")

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "xgb_a"
    assert body["dataset"] == "ulb"
    assert body["params"] == {"max_depth": 3}
    assert body["metrics"]["validation"]["pr_auc"] == 0.8


def test_missing_experiment_gives_404(client):
    assert client.get("/experiments/999").status_code == 404


def test_filter_is_applied_before_pagination(client):
    first = client.get(
        "/experiments", params={"algorithm": "xgboost", "limit": 2, "offset": 0}
    ).json()
    second = client.get(
        "/experiments", params={"algorithm": "xgboost", "limit": 2, "offset": 2}
    ).json()

    assert first["total"] == second["total"] == 4
    assert [item["name"] for item in first["items"]] == ["xgb_a", "xgb_b"]
    assert [item["name"] for item in second["items"]] == ["xgb_c", "xgb_d"]


def test_filters_can_be_combined(client):
    body = client.get(
        "/experiments", params={"dataset": "paysim", "status": "rejected"}
    ).json()

    assert [item["name"] for item in body["items"]] == ["xgb_c"]


def test_no_matches_give_empty_list(client):
    response = client.get("/experiments", params={"algorithm": "unknown"})

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


@pytest.mark.parametrize(
    "params",
    [{"limit": 0}, {"limit": -1}, {"offset": -1}, {"dataset": "unknown"}],
)
def test_invalid_query_gives_422(client, params):
    assert client.get("/experiments", params=params).status_code == 422


def test_create_and_delete_change_data(client, auth_headers):
    created = client.post("/experiments", json=NEW_EXPERIMENT, headers=auth_headers)
    assert created.status_code == 201
    url = f"/experiments/{created.json()['id']}"
    assert client.get(url).json()["name"] == "xgb_new"

    assert client.delete(url, headers=auth_headers).status_code == 204
    assert client.get(url).status_code == 404


def test_create_without_token_keeps_data(client):
    response = client.post("/experiments", json=NEW_EXPERIMENT)

    assert response.status_code == 401
    assert client.get("/experiments").json()["total"] == 5


def test_duplicate_gives_409(client, auth_headers):
    client.post("/experiments", json=NEW_EXPERIMENT, headers=auth_headers)
    response = client.post("/experiments", json=NEW_EXPERIMENT, headers=auth_headers)

    assert response.status_code == 409


def test_invalid_body_gives_422(client, auth_headers):
    metrics = {"validation": {**NEW_EXPERIMENT["metrics"]["validation"], "pr_auc": 2}}
    response = client.post(
        "/experiments",
        json={**NEW_EXPERIMENT, "metrics": metrics},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_non_finite_param_gives_422(client, auth_headers):
    body = json.dumps({**NEW_EXPERIMENT, "params": {"learning_rate": float("nan")}})
    response = client.post(
        "/experiments",
        content=body,
        headers={**auth_headers, "Content-Type": "application/json"},
    )

    assert response.status_code == 422
