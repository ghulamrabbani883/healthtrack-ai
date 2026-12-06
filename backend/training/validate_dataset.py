
import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

DATASET_PATH = DATA_DIR / "symptoms_dataset.csv"
VOCABULARY_PATH = DATA_DIR / "symptom_vocabulary.json"


def validate_dataset(
    dataset_path: Path = DATASET_PATH,
) -> dict:
    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    dataset = pd.read_csv(dataset_path)

    required_columns = {"symptoms", "condition"}

    if not required_columns.issubset(dataset.columns):
        raise ValueError("Dataset is missing required columns.")

    if dataset.empty:
        raise ValueError("Dataset cannot be empty.")

    if dataset[list(required_columns)].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    with VOCABULARY_PATH.open(encoding="utf-8") as file:
        vocabulary = set(json.load(file).keys())

    symptom_sets = []

    for index, row in dataset.iterrows():
        symptoms = row["symptoms"].split("|")

        if len(symptoms) < 3:
            raise ValueError(
                f"Record {index} contains fewer than 3 symptoms."
            )

        if len(symptoms) != len(set(symptoms)):
            raise ValueError(
                f"Record {index} contains duplicate symptoms."
            )

        unknown = set(symptoms) - vocabulary

        if unknown:
            raise ValueError(
                f"Record {index} contains unknown symptoms: {unknown}"
            )

        symptom_sets.append(
            (row["symptoms"], row["condition"])
        )

    if len(symptom_sets) != len(set(symptom_sets)):
        raise ValueError(
            "Dataset contains duplicate symptom-condition records."
        )

    class_counts = dataset["condition"].value_counts()

    if len(class_counts) < 3:
        raise ValueError(
            "At least three condition classes are required."
        )

    if (class_counts < 2).any():
        raise ValueError(
            "Every condition must have at least two examples."
        )

    return {
        "total_records": len(dataset),
        "total_conditions": dataset["condition"].nunique(),
        "total_symptoms": len(vocabulary),
        "minimum_examples_per_condition": int(class_counts.min()),
        "maximum_examples_per_condition": int(class_counts.max()),
        "valid": True,
    }


if __name__ == "__main__":
    report = validate_dataset()

    print("\nDataset validation successful!")

    for key, value in report.items():
        print(f"{key}: {value}")
