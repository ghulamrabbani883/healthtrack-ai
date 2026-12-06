
import pandas as pd
import pytest

from training.generate_dataset import generate_dataset
from training.validate_dataset import validate_dataset
from pathlib import Path


def test_dataset_generation(tmp_path):
    output_path = tmp_path / "test_dataset.csv"

    dataset = generate_dataset(
        output_path=output_path,
        samples_per_condition=80,
        seed=42,
    )

    assert output_path.exists()
    assert not dataset.empty
    assert dataset["condition"].nunique() == 20


def test_dataset_generation_is_reproducible(tmp_path):
    first = generate_dataset(
        output_path=tmp_path / "first.csv",
        samples_per_condition=80,
        seed=42,
    )

    second = generate_dataset(
        output_path=tmp_path / "second.csv",
        samples_per_condition=80,
        seed=42,
    )

    pd.testing.assert_frame_equal(first, second)


def test_valid_dataset(tmp_path):
    output_path = tmp_path / "valid.csv"

    generate_dataset(output_path=output_path)

    report = validate_dataset(output_path)

    assert report["valid"] is True
    assert report["total_conditions"] == 20


def test_missing_dataset():
    with pytest.raises(FileNotFoundError):
        validate_dataset(Path("/invalid/path.csv"))



def test_dataset_has_balanced_classes(tmp_path):
    output = tmp_path / "balanced.csv"

    df = generate_dataset(
        output_path=output,
        samples_per_condition=60,
        seed=42,
    )

    counts = df["condition"].value_counts()

    assert len(counts) == 20
    assert counts.min() == 60
    assert counts.max() == 60


def test_dataset_has_unique_samples_per_condition(tmp_path):
    output = tmp_path / "unique.csv"

    df = generate_dataset(
        output_path=output,
        samples_per_condition=60,
        seed=42,
    )

    assert not df.duplicated(
        subset=["symptoms", "condition"]
    ).any()
