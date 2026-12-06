from fastapi.testclient import TestClient

from app.core.database import Database
from app.main import app


def test_application_starts_when_model_loading_fails(monkeypatch, tmp_path):
    def fail_model_loading(self):
        raise FileNotFoundError("Model file is missing")

    monkeypatch.setattr(
        "app.main.PredictionService.load_model",
        fail_model_loading,
    )

    database_path = tmp_path / "startup_test.db"

    monkeypatch.setattr(
        "app.main.Database",
        lambda: Database(database_path),
    )

    with TestClient(app) as test_client:
        root_response = test_client.get("/")
        symptoms_response = test_client.get("/api/v1/symptoms")

        assert root_response.status_code == 200
        assert symptoms_response.status_code == 503