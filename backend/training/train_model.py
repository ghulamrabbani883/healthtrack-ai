
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer


BACKEND_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = BACKEND_DIR / "data" / "symptoms_dataset.csv"
MODEL_PATH = BACKEND_DIR / "models" / "healthtrack_model.joblib"
METRICS_PATH = BACKEND_DIR / "models" / "evaluation_metrics.json"


def load_training_data(
    dataset_path: Path = DATASET_PATH,
) -> tuple[list[list[str]], list[str]]:
    """Load and validate the symptom-condition dataset."""

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {dataset_path}"
        )

    df = pd.read_csv(dataset_path)

    required_columns = {"symptoms", "condition"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Dataset must contain columns: {sorted(required_columns)}"
        )

    if df.empty:
        raise ValueError("Training dataset is empty.")

    if df[list(required_columns)].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    X = [
        [symptom.strip() for symptom in value.split("|")]
        for value in df["symptoms"].astype(str)
    ]

    y = df["condition"].astype(str).tolist()

    if any(not symptoms or any(not symptom for symptom in symptoms)
           for symptoms in X):
        raise ValueError("Every record must contain valid symptoms.")

    if any(len(symptoms) != len(set(symptoms)) for symptoms in X):
        raise ValueError("Dataset contains duplicate symptoms in a record.")

    if len(set(y)) < 3:
        raise ValueError("At least three condition classes are required.")

    return X, y


def train_and_evaluate(
    dataset_path: Path = DATASET_PATH,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
    random_state: int = 42,
) -> dict[str, Any]:
    """Train, evaluate, and save the symptom classification model."""

    X, y = load_training_data(dataset_path)

    # Split data while preserving the class distribution.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=random_state,
        stratify=y,
    )

    # Convert symptom lists into multi-hot feature vectors.
    encoder = MultiLabelBinarizer()

    X_train_encoded = encoder.fit_transform(X_train)
    X_test_encoded = encoder.transform(X_test)

    # Train the multiclass classifier.
    classifier = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=random_state,
    )

    classifier.fit(X_train_encoded, y_train)

    # Evaluate on the held-out test set.
    predictions = classifier.predict(X_test_encoded)

    accuracy = accuracy_score(y_test, predictions)

    report = classification_report(
        y_test,
        predictions,
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=classifier.classes_,
    )

    metrics = {
        "accuracy": float(accuracy),
        "macro_precision": float(report["macro avg"]["precision"]),
        "macro_recall": float(report["macro avg"]["recall"]),
        "macro_f1": float(report["macro avg"]["f1-score"]),
        "weighted_f1": float(report["weighted avg"]["f1-score"]),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "number_of_conditions": len(set(y)),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "condition_labels": classifier.classes_.tolist(),
    }

    # Save encoder and classifier together.
    model_bundle = {
        "feature_encoder": encoder,
        "classifier": classifier,
        "model_version": "1.0.0",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "symptom_vocabulary": sorted(encoder.classes_.tolist()),
        "condition_labels": classifier.classes_.tolist(),
        "metrics": metrics,
    }

    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model_bundle, model_path)

    with metrics_path.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2)

    print("\n" + "=" * 55)
    print("HEALTHTRACK AI - MODEL TRAINING REPORT")
    print("=" * 55)

    print(f"Dataset records:     {len(X)}")
    print(f"Training samples:    {len(X_train)}")
    print(f"Testing samples:     {len(X_test)}")
    print(f"Conditions:          {len(set(y))}")
    print(f"Symptoms:            {len(encoder.classes_)}")

    print("\nEvaluation Metrics")
    print("-" * 55)
    print(f"Accuracy:            {accuracy:.4f}")
    print(f"Macro Precision:     {metrics['macro_precision']:.4f}")
    print(f"Macro Recall:        {metrics['macro_recall']:.4f}")
    print(f"Macro F1:            {metrics['macro_f1']:.4f}")
    print(f"Weighted F1:         {metrics['weighted_f1']:.4f}")

    print("\nClassification Report")
    print("-" * 55)
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0,
        )
    )

    print(f"\nModel saved: {model_path}")
    print(f"Metrics saved: {metrics_path}")
    print("=" * 55)

    return {
        "model_bundle": model_bundle,
        "metrics": metrics,
        "model_path": model_path,
    }


def predict_top_conditions(
    model_bundle: dict[str, Any],
    symptoms: list[str],
    top_n: int = 3,
) -> list[dict[str, Any]]:
    """Return the top N condition candidates for supplied symptoms."""

    if not symptoms:
        raise ValueError("At least one symptom is required.")

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    encoder = model_bundle["feature_encoder"]
    classifier = model_bundle["classifier"]

    # Remove duplicate symptoms while preserving their order.
    normalized_symptoms = list(dict.fromkeys(symptoms))

    # Reject symptoms outside the trained vocabulary.
    unknown_symptoms = (
        set(normalized_symptoms) - set(encoder.classes_)
    )

    if unknown_symptoms:
        raise ValueError(
            f"Unknown symptoms: {sorted(unknown_symptoms)}"
        )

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


if __name__ == "__main__":
    train_and_evaluate()
