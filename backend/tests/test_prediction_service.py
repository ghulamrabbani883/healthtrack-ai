
import pytest

from app.services.prediction_service import PredictionService


class FakeEncoder:
    """Minimal replacement for MultiLabelBinarizer."""

    def transform(self, symptoms):
        self.received_symptoms = symptoms
        return symptoms


class FakeClassifier:
    """Deterministic classifier for unit tests."""

    classes_ = [
        "Common Cold",
        "Influenza",
        "Migraine",
        "Sinusitis",
    ]

    def predict_proba(self, encoded):
        return [[0.2, 0.7, 0.1, 0.5]]


def create_model_bundle():
    return {
        "feature_encoder": FakeEncoder(),
        "classifier": FakeClassifier(),
        "condition_labels": [
            "Common Cold",
            "Influenza",
            "Migraine",
            "Sinusitis",
        ],
        "symptom_vocabulary": [
            "fever",
            "headache",
            "cough",
        ],
    }


def create_loaded_service(monkeypatch, tmp_path):
    model_path = tmp_path / "fake_model.joblib"
    model_path.touch()

    bundle = create_model_bundle()

    monkeypatch.setattr(
        "app.services.prediction_service.joblib.load",
        lambda path: bundle,
    )

    service = PredictionService(model_path=model_path)
    service.load_model()

    return service, bundle


def test_missing_model_file_raises_error(tmp_path):
    service = PredictionService(
        model_path=tmp_path / "missing_model.joblib"
    )

    with pytest.raises(FileNotFoundError):
        service.load_model()


def test_invalid_model_bundle_raises_error(monkeypatch, tmp_path):
    model_path = tmp_path / "invalid_model.joblib"
    model_path.touch()

    monkeypatch.setattr(
        "app.services.prediction_service.joblib.load",
        lambda path: {"feature_encoder": FakeEncoder()},
    )

    service = PredictionService(model_path=model_path)

    with pytest.raises(
        ValueError,
        match="Model bundle is missing required components",
    ):
        service.load_model()


def test_model_loads_successfully(monkeypatch, tmp_path):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    assert service.is_loaded is True


def test_symptom_vocabulary_is_available(monkeypatch, tmp_path):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    assert service.symptom_vocabulary == {
        "fever",
        "headache",
        "cough",
    }


def test_symptom_vocabulary_requires_loaded_model():
    service = PredictionService()

    with pytest.raises(
        RuntimeError,
        match="Prediction model is not loaded",
    ):
        _ = service.symptom_vocabulary


def test_prediction_returns_top_three_ranked_conditions(
    monkeypatch,
    tmp_path,
):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    predictions = service.predict(["fever", "headache"])

    assert len(predictions) == 3

    assert predictions == [
        {"condition": "Influenza", "score": 0.7},
        {"condition": "Sinusitis", "score": 0.5},
        {"condition": "Common Cold", "score": 0.2},
    ]


def test_prediction_rejects_empty_symptoms(monkeypatch, tmp_path):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    with pytest.raises(
        ValueError,
        match="At least one symptom is required",
    ):
        service.predict([])


def test_prediction_rejects_unknown_symptoms(monkeypatch, tmp_path):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    with pytest.raises(
        ValueError,
        match="Unknown symptoms",
    ):
        service.predict(["fever", "unknown_symptom"])


def test_prediction_rejects_invalid_top_n(monkeypatch, tmp_path):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    with pytest.raises(
        ValueError,
        match="top_n must be at least 1",
    ):
        service.predict(["fever"], top_n=0)


def test_prediction_returns_all_conditions_when_top_n_is_large(
    monkeypatch,
    tmp_path,
):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    predictions = service.predict(["fever"], top_n=10)

    assert len(predictions) == 4



def test_non_dictionary_model_bundle_is_rejected(monkeypatch, tmp_path):
    model_path = tmp_path / "invalid_model.joblib"
    model_path.touch()

    monkeypatch.setattr(
        "app.services.prediction_service.joblib.load",
        lambda path: [],
    )

    service = PredictionService(model_path=model_path)

    with pytest.raises(
        ValueError,
        match="Model bundle must be a dictionary",
    ):
        service.load_model()


def test_invalid_symptom_vocabulary_is_rejected(monkeypatch, tmp_path):
    model_path = tmp_path / "invalid_model.joblib"
    model_path.touch()

    bundle = create_model_bundle()
    bundle["symptom_vocabulary"] = "fever"

    monkeypatch.setattr(
        "app.services.prediction_service.joblib.load",
        lambda path: bundle,
    )

    service = PredictionService(model_path=model_path)

    with pytest.raises(
        ValueError,
        match="invalid symptom vocabulary",
    ):
        service.load_model()


def test_prediction_rejects_whitespace_only_symptoms(
    monkeypatch,
    tmp_path,
):
    service, _ = create_loaded_service(monkeypatch, tmp_path)

    with pytest.raises(
        ValueError,
        match="At least one symptom is required",
    ):
        service.predict(["   ", "\t", ""])
