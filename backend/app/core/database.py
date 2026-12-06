
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BACKEND_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BACKEND_DIR / "data" / "healthtrack.db"


class Database:
    """SQLite persistence for prediction history."""

    def __init__(
        self,
        database_path: Path = DATABASE_PATH,
        timeout: float = 5.0,
    ):
        self.database_path = database_path
        self.timeout = timeout

    def _connect(self) -> sqlite3.Connection:
        """Create a configured SQLite connection."""
        return sqlite3.connect(
            self.database_path,
            timeout=self.timeout,
        )

    def initialize(self) -> None:
        """Create the database and required tables."""

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS prediction_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symptoms TEXT NOT NULL,
                        predictions TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )

    def save_prediction(
        self,
        symptoms: list[str],
        predictions: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Persist a prediction result and return its record."""

        if not isinstance(symptoms, list) or not all(
            isinstance(symptom, str) for symptom in symptoms
        ):
            raise ValueError("Symptoms must be a list of strings.")

        if not isinstance(predictions, list) or not all(
            isinstance(prediction, dict) for prediction in predictions
        ):
            raise ValueError("Predictions must be a list of dictionaries.")

        serialized_symptoms = json.dumps(
            symptoms,
            allow_nan=False,
        )
        serialized_predictions = json.dumps(
            predictions,
            allow_nan=False,
        )

        created_at = datetime.now(timezone.utc).isoformat()

        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO prediction_history (
                        symptoms,
                        predictions,
                        created_at
                    )
                    VALUES (?, ?, ?)
                    """,
                    (
                        serialized_symptoms,
                        serialized_predictions,
                        created_at,
                    ),
                )

                record_id = cursor.lastrowid

        return {
            "id": record_id,
            "symptoms": symptoms,
            "predictions": predictions,
            "created_at": created_at,
        }

    def get_history(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Retrieve prediction history, newest first."""

        if limit < 1:
            raise ValueError("limit must be at least 1.")

        if offset < 0:
            raise ValueError("offset cannot be negative.")

        with closing(self._connect()) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT id, symptoms, predictions, created_at
                FROM prediction_history
                ORDER BY id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()

        return [
            {
                "id": row["id"],
                "symptoms": json.loads(row["symptoms"]),
                "predictions": json.loads(row["predictions"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def close(self) -> None:
        """Compatibility method; connections are closed per operation."""
        return None
