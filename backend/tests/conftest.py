
import pytest
from fastapi.testclient import TestClient

from app.core.database import Database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Create a test client with an isolated temporary SQLite database."""

    test_database_path = tmp_path / "test_healthtrack.db"

    monkeypatch.setattr(
        "app.main.Database",
        lambda: Database(database_path=test_database_path),
    )

    with TestClient(app) as test_client:
        yield test_client
