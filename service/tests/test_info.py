def test_info_describes_service(client):
    response = client.get("/info")

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Fraud Experiments API"
    assert body["datasets"] == ["ulb", "sparkov", "paysim"]
    assert body["main_metric"] == "pr_auc"
