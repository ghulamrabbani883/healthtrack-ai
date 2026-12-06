
def test_health_reports_loaded_model(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_prediction_returns_three_conditions(client):
    response = client.post(
        "/api/v1/predict",
        json={
            "symptoms": ["fever", "cough", "fatigue"]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["predictions"]) == 3
    assert data["id"] is not None
    assert data["symptoms"] == ["fever", "cough", "fatigue"]
    assert "disclaimer" in data

    for prediction in data["predictions"]:
        assert "condition" in prediction
        assert 0 <= prediction["score"] <= 1


def test_empty_symptoms_returns_required_message(client):
    response = client.post(
        "/api/v1/predict",
        json={"symptoms": []},
    )

    assert response.status_code == 422

    assert response.json()["detail"] == (
        "Please enter at least one symptom"
    )


def test_unknown_symptom_is_rejected(client):
    response = client.post(
        "/api/v1/predict",
        json={
            "symptoms": ["unknown_symptom"]
        },
    )

    assert response.status_code == 422


def test_prediction_is_saved_in_history(client):
    prediction_response = client.post(
        "/api/v1/predict",
        json={
            "symptoms": ["fever", "headache", "fatigue"]
        },
    )

    assert prediction_response.status_code == 200

    prediction_id = prediction_response.json()["id"]

    history_response = client.get("/api/v1/history")

    assert history_response.status_code == 200

    history = history_response.json()

    assert history["total_returned"] >= 1

    assert any(
        item["id"] == prediction_id
        for item in history["items"]
    )


def test_missing_symptoms_returns_required_message(client):
    response = client.post("/api/v1/predict", json={})

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Please enter at least one symptom"
    )


def test_empty_symptoms_returns_required_message(client):
    response = client.post(
        "/api/v1/predict",
        json={"symptoms": []},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Please enter at least one symptom"
    )


def test_whitespace_only_symptoms_returns_required_message(client):
    response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["   ", "\t", ""]},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Please enter at least one symptom"
    )


def test_symptoms_are_normalized_and_deduplicated(client):
    response = client.post(
        "/api/v1/predict",
        json={
            "symptoms": [
                " FEVER ",
                "headache",
                "fever",
                " HEADACHE ",
            ]
        },
    )

    assert response.status_code == 200
    assert response.json()["symptoms"] == ["fever", "headache"]


def test_string_instead_of_symptom_list_is_rejected(client):
    response = client.post(
        "/api/v1/predict",
        json={"symptoms": "fever"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] != (
        "Please enter at least one symptom"
    )


def test_prediction_failure_returns_generic_error(client, monkeypatch):
    def raise_prediction_error(symptoms, top_n=3):
        raise RuntimeError("Internal model failure")

    monkeypatch.setattr(
        client.app.state.prediction_service,
        "predict",
        raise_prediction_error,
    )

    response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["fever"]},
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Unable to predict conditions at this time"
    }


def test_failed_prediction_is_not_saved_to_history(client, monkeypatch):
    def raise_prediction_error(symptoms, top_n=3):
        raise RuntimeError("Internal model failure")

    monkeypatch.setattr(
        client.app.state.prediction_service,
        "predict",
        raise_prediction_error,
    )

    prediction_response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["fever"]},
    )

    assert prediction_response.status_code == 503

    history_response = client.get("/api/v1/history")

    assert history_response.status_code == 200
    assert history_response.json()["total_returned"] == 0
    assert history_response.json()["items"] == []
