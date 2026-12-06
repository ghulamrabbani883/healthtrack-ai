
def test_history_returns_empty_list_for_new_database(client):
    response = client.get("/api/v1/history")

    assert response.status_code == 200
    assert response.json()["total_returned"] == 0
    assert response.json()["items"] == []


def test_history_returns_saved_predictions(client):
    prediction_response = client.post(
        "/api/v1/predict",
        json={"symptoms": ["fever", "headache"]},
    )

    assert prediction_response.status_code == 200

    prediction_id = prediction_response.json()["id"]

    history_response = client.get("/api/v1/history")

    assert history_response.status_code == 200

    history = history_response.json()

    assert history["total_returned"] == 1
    assert len(history["items"]) == 1
    assert history["items"][0]["id"] == prediction_id
    assert history["items"][0]["symptoms"] == ["fever", "headache"]


def test_history_pagination(client):
    for symptoms in [
        ["fever"],
        ["headache"],
        ["cough"],
    ]:
        response = client.post(
            "/api/v1/predict",
            json={"symptoms": symptoms},
        )
        assert response.status_code == 200

    first_page = client.get(
        "/api/v1/history",
        params={"limit": 2, "offset": 0},
    )

    second_page = client.get(
        "/api/v1/history",
        params={"limit": 2, "offset": 2},
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert first_page.json()["total_returned"] == 2
    assert len(first_page.json()["items"]) == 2

    assert second_page.json()["total_returned"] == 1
    assert len(second_page.json()["items"]) == 1

    first_ids = {
        item["id"] for item in first_page.json()["items"]
    }
    second_ids = {
        item["id"] for item in second_page.json()["items"]
    }

    assert first_ids.isdisjoint(second_ids)


def test_history_rejects_invalid_pagination_parameters(client):
    invalid_limit = client.get(
        "/api/v1/history",
        params={"limit": 0},
    )

    invalid_offset = client.get(
        "/api/v1/history",
        params={"offset": -1},
    )

    assert invalid_limit.status_code == 422
    assert invalid_offset.status_code == 422
