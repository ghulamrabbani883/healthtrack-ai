
from pathlib import Path
from typing import Any

import joblib


BACKEND_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BACKEND_DIR / "models" / "healthtrack_model.joblib"


class PredictionService:
    """Loads and serves the trained HealthTrack classification model."""

    def __init__(self, model_path: Path = MODEL_PATH):
        self.model_path = model_path
        self.model_bundle: dict[str, Any] | None = None

    def load_model(self) -> None:
        """Load and validate the trained model bundle."""

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Trained model not found: {self.model_path}"
            )

        bundle = joblib.load(self.model_path)

        if not isinstance(bundle, dict):
            raise ValueError("Model bundle must be a dictionary.")

        required_keys = {
            "feature_encoder",
            "classifier",
            "condition_labels",
            "symptom_vocabulary",
        }

        if not required_keys.issubset(bundle):
            raise ValueError("Model bundle is missing required components.")

        if not isinstance(bundle["symptom_vocabulary"], (list, tuple, set)):
            raise ValueError("Model bundle has an invalid symptom vocabulary.")

        self.model_bundle = bundle

    @property
    def is_loaded(self) -> bool:
        return self.model_bundle is not None

    @property
    def symptom_vocabulary(self) -> set[str]:
        if not self.model_bundle:
            raise RuntimeError("Prediction model is not loaded.")

        return set(self.model_bundle["symptom_vocabulary"])

    def predict(
        self,
        symptoms: list[str],
        top_n: int = 3,
    ) -> list[dict[str, Any]]:
        """Generate top-N condition candidates."""

        if not self.model_bundle:
            raise RuntimeError("Prediction model is not loaded.")

        if not symptoms:
            raise ValueError("At least one symptom is required.")

        if top_n < 1:
            raise ValueError("top_n must be at least 1.")

        normalized_symptoms = list(
            dict.fromkeys(
                symptom.strip().lower()
                for symptom in symptoms
                if symptom.strip()
            )
        )

        if not normalized_symptoms:
            raise ValueError("At least one symptom is required.")

        unknown_symptoms = (
            set(normalized_symptoms) - self.symptom_vocabulary
        )

        if unknown_symptoms:
            raise ValueError(
                f"Unknown symptoms: {sorted(unknown_symptoms)}"
            )

        encoder = self.model_bundle["feature_encoder"]
        classifier = self.model_bundle["classifier"]

        encoded = encoder.transform([normalized_symptoms])
        scores = classifier.predict_proba(encoded)[0]
        labels = classifier.classes_

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True,
        )[:min(top_n, len(labels))]

        return [
            {
                "condition": str(labels[index]),
                "score": round(float(scores[index]), 4),
            }
            for index in ranked_indices
        ]
