
def test_symptoms_endpoint_returns_503_when_model_unavailable(
    client,
):
    client.app.state.prediction_service.model_bundle = None

    response = client.get("/api/v1/symptoms")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Unable to load symptoms at this time"
    )


def test_prediction_returns_503_when_model_unavailable(client):
    client.app.state.prediction_service.model_bundle = None

    response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["fever"]},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Unable to predict conditions at this time"
    )


def test_history_returns_503_when_database_fails(
    client,
    monkeypatch,
):
    def raise_database_error(*args, **kwargs):
        raise RuntimeError("Internal database failure")

    monkeypatch.setattr(
        client.app.state.database,
        "get_history",
        raise_database_error,
    )

    response = client.get("/api/v1/history")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Unable to retrieve prediction history"
    )


def test_prediction_returns_503_when_database_save_fails(
    client,
    monkeypatch,
):
    def raise_database_error(*args, **kwargs):
        raise RuntimeError("Internal database failure")

    monkeypatch.setattr(
        client.app.state.database,
        "save_prediction",
        raise_database_error,
    )

    response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["fever"]},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Unable to predict conditions at this time"
    )

    history = client.get("/api/v1/history")

    assert history.status_code == 200
    assert history.json()["total_returned"] == 0
