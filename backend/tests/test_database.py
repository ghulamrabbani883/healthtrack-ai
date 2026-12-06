
import pytest

from app.core.database import Database


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "test_healthtrack.db")
    db.initialize()
    return db


def test_save_and_retrieve_prediction(database):
    symptoms = ["fever", "headache"]
    predictions = [
        {"condition": "Influenza", "score": 0.75},
        {"condition": "Common Cold", "score": 0.55},
    ]

    saved = database.save_prediction(symptoms, predictions)
    history = database.get_history()

    assert saved["id"] == 1
    assert saved["symptoms"] == symptoms
    assert saved["predictions"] == predictions

    assert len(history) == 1
    assert history[0]["id"] == saved["id"]
    assert history[0]["symptoms"] == symptoms
    assert history[0]["predictions"] == predictions


def test_save_prediction_rejects_invalid_symptoms(database):
    with pytest.raises(ValueError, match="Symptoms must be a list"):
        database.save_prediction(
            ["fever", None],
            [{"condition": "Influenza", "score": 0.8}],
        )


def test_save_prediction_rejects_invalid_predictions(database):
    with pytest.raises(
        ValueError,
        match="Predictions must be a list",
    ):
        database.save_prediction(
            ["fever"],
            ["invalid prediction"],
        )


def test_save_prediction_rejects_non_finite_json_values(database):
    with pytest.raises(ValueError):
        database.save_prediction(
            ["fever"],
            [{"condition": "Influenza", "score": float("nan")}],
        )

    assert database.get_history() == []


def test_get_history_rejects_invalid_pagination(database):
    with pytest.raises(ValueError, match="limit"):
        database.get_history(limit=0)

    with pytest.raises(ValueError, match="offset"):
        database.get_history(offset=-1)


def test_history_is_returned_newest_first(database):
    first = database.save_prediction(
        ["fever"],
        [{"condition": "Influenza", "score": 0.8}],
    )

    second = database.save_prediction(
        ["headache"],
        [{"condition": "Migraine", "score": 0.7}],
    )

    history = database.get_history()

    assert history[0]["id"] == second["id"]
    assert history[1]["id"] == first["id"]

