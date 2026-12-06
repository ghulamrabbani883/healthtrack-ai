
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class PredictionRequest(BaseModel):
    symptoms: list[str] = Field(
        default_factory=list,
        validate_default=True,
    )

    @field_validator("symptoms")
    @classmethod
    def validate_symptoms(cls, symptoms: list[str]) -> list[str]:
        normalized = [
            symptom.strip().lower()
            for symptom in symptoms
            if symptom.strip()
        ]

        if not normalized:
            raise ValueError("Please enter at least one symptom")

        return list(dict.fromkeys(normalized))


class ConditionPrediction(BaseModel):
    condition: str
    score: float = Field(ge=0, le=1)


class PredictionResponse(BaseModel):
    id: int
    symptoms: list[str]
    predictions: list[ConditionPrediction]
    created_at: datetime
    disclaimer: str


class PredictionHistoryItem(BaseModel):
    id: int
    symptoms: list[str]
    predictions: list[ConditionPrediction]
    created_at: datetime


class PredictionHistoryResponse(BaseModel):
    total_returned: int
    items: list[PredictionHistoryItem]
