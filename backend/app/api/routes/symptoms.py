
from fastapi import APIRouter, HTTPException, Request

router = APIRouter(tags=["Symptoms"])


@router.get("/symptoms")
def get_symptoms(request: Request) -> dict[str, list[str]]:
    """Return the canonical symptoms supported by the trained model."""
    try:
        vocabulary = request.app.state.prediction_service.symptom_vocabulary

        if isinstance(vocabulary, dict):
            symptoms = list(vocabulary.keys())
        else:
            symptoms = list(vocabulary)

        return {"symptoms": sorted(symptoms)}

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to load symptoms at this time",
        ) from exc
