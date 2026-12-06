
import json
import random
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

VOCABULARY_PATH = DATA_DIR / "symptom_vocabulary.json"
DATASET_PATH = DATA_DIR / "symptoms_dataset.csv"


# Synthetic symptom profiles for ML engineering demonstration.
# These are not clinically validated associations.
CONDITION_PROFILES = {
    "Common Cold": {
        "core": ["runny_nose", "sore_throat", "sneezing"],
        "additional": ["cough", "nasal_congestion", "fatigue", "headache"],
    },
    "Influenza": {
        "core": ["fever", "chills", "body_ache"],
        "additional": ["fatigue", "headache", "cough", "sore_throat"],
    },
    "Bronchitis": {
        "core": ["cough", "fatigue", "chest_discomfort"],
        "additional": ["fever", "sore_throat", "shortness_of_breath"],
    },
    "Pneumonia": {
        "core": ["fever", "cough", "shortness_of_breath"],
        "additional": ["fatigue", "chills", "chest_discomfort"],
    },
    "Migraine": {
        "core": ["throbbing_headache", "nausea", "light_sensitivity"],
        "additional": ["dizziness", "fatigue", "headache"],
    },
    "Tension Headache": {
        "core": ["headache", "fatigue", "difficulty_sleeping"],
        "additional": ["restlessness", "dizziness"],
    },
    "Gastroenteritis": {
        "core": ["nausea", "vomiting", "diarrhea"],
        "additional": ["stomach_pain", "fever", "fatigue"],
    },
    "Acid Reflux": {
        "core": ["heartburn", "acid_reflux", "stomach_pain"],
        "additional": ["bloating", "nausea"],
    },
    "Food Intolerance": {
        "core": ["bloating", "stomach_pain", "diarrhea"],
        "additional": ["nausea", "fatigue"],
    },
    "Allergic Rhinitis": {
        "core": ["sneezing", "runny_nose", "itchy_eyes"],
        "additional": ["nasal_congestion", "headache"],
    },
    "Skin Allergy": {
        "core": ["skin_rash", "itchy_skin", "dry_skin"],
        "additional": ["fatigue"],
    },
    "Diabetes": {
        "core": ["frequent_urination", "excessive_thirst", "blurred_vision"],
        "additional": ["fatigue", "dry_mouth", "weakness"],
    },
    "Hypothyroidism": {
        "core": ["fatigue", "cold_sensitivity", "dry_skin"],
        "additional": ["hair_loss", "weakness"],
    },
    "Anemia": {
        "core": ["fatigue", "pale_skin", "weakness"],
        "additional": ["dizziness", "shortness_of_breath"],
    },
    "Dehydration": {
        "core": ["dry_mouth", "dizziness", "weakness"],
        "additional": ["fatigue", "headache", "excessive_thirst"],
    },
    "Urinary Tract Infection": {
        "core": ["urinary_burning", "urinary_urgency", "frequent_urination"],
        "additional": ["fever", "stomach_pain", "fatigue"],
    },
    "Sinusitis": {
        "core": ["facial_pressure", "nasal_congestion", "headache"],
        "additional": ["runny_nose", "fever", "sensitivity_to_smell"],
    },
    "Insomnia": {
        "core": ["difficulty_sleeping", "fatigue", "restlessness"],
        "additional": ["headache", "weakness"],
    },
    "Dermatitis": {
        "core": ["skin_rash", "itchy_skin", "dry_skin"],
        "additional": ["fatigue"],
    },
    "Food Poisoning": {
        "core": ["vomiting", "diarrhea", "stomach_pain"],
        "additional": ["nausea", "fever", "weakness"],
    },
}


def load_vocabulary() -> set[str]:
    with VOCABULARY_PATH.open(encoding="utf-8") as file:
        vocabulary = json.load(file)

    return set(vocabulary.keys())



def generate_dataset(
    output_path=DATASET_PATH,
    samples_per_condition=60,
    seed=42,
):
    if samples_per_condition < 2:
        raise ValueError("At least two samples per condition are required.")

    rng = random.Random(seed)
    vocabulary = load_vocabulary()

    records = []

    for condition, profile in CONDITION_PROFILES.items():
        core = profile["core"]
        additional = profile["additional"]

        if len(core) < 2:
            raise ValueError(
                f"{condition} must have at least two core symptoms."
            )

        unknown = (set(core) | set(additional)) - set(vocabulary)

        if unknown:
            raise ValueError(
                f"{condition} contains unknown symptoms: {sorted(unknown)}"
            )

        unique_combinations = set()
        max_attempts = samples_per_condition * 500

        for _ in range(max_attempts):
            if len(unique_combinations) >= samples_per_condition:
                break

            combination = generate_symptom_combination(
                core=core,
                additional=additional,
                vocabulary=vocabulary,
                rng=rng,
            )

            unique_combinations.add(combination)

        if len(unique_combinations) < samples_per_condition:
            raise ValueError(
                f"Could only generate {len(unique_combinations)} "
                f"unique samples for {condition}. "
                "Expand its symptom profile."
            )

        for combination in unique_combinations:
            records.append({
                "symptoms": combination,
                "condition": condition,
            })

    df = pd.DataFrame(records)

    df = df.sample(
        frac=1,
        random_state=seed,
    ).reset_index(drop=True)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print("Dataset generated successfully!")
    print(f"Total records: {len(df)}")
    print(f"Unique conditions: {df['condition'].nunique()}")
    print("\nCondition distribution:")
    print(df["condition"].value_counts())

    return df


def generate_symptom_combination(
    core: list[str],
    additional: list[str],
    vocabulary: list[str],
    rng: random.Random,
) -> str:
    """Generate a varied synthetic symptom combination."""

    selected = set()

    # Include at least two core symptoms.
    core_count = rng.randint(min(2, len(core)), len(core))
    selected.update(rng.sample(core, core_count))

    # Add a variable number of additional symptoms.
    available_additional = [
        symptom for symptom in additional
        if symptom not in selected
    ]

    if available_additional:
        additional_count = rng.randint(
            1, min(4, len(available_additional))
        )
        selected.update(
            rng.sample(available_additional, additional_count)
        )

    # Occasionally introduce background variation.
    # These are synthetic variations, not clinical associations.
    remaining = [
        symptom for symptom in vocabulary
        if symptom not in selected
        and symptom not in core
        and symptom not in additional
    ]

    noise_count = rng.choices(
        [0, 1, 2],
        weights=[65, 30, 5],
        k=1,
    )[0]

    if remaining and noise_count:
        selected.update(
            rng.sample(remaining, min(noise_count, len(remaining)))
        )

    # Ensure at least three symptoms.
    if len(selected) < 3:
        remaining = [
            symptom for symptom in vocabulary
            if symptom not in selected
        ]
        selected.update(
            rng.sample(remaining, min(3 - len(selected), len(remaining)))
        )

    return "|".join(sorted(selected))


if __name__ == "__main__":
    dataset = generate_dataset()

    print("Dataset generated successfully!")
    print(f"Total records: {len(dataset)}")
    print(f"Unique conditions: {dataset['condition'].nunique()}")
    print("\nCondition distribution:")
    print(dataset["condition"].value_counts())
    print(f"\nSaved to: {DATASET_PATH}")
