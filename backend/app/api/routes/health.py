
from fastapi import APIRouter, Request


router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(request: Request):
    prediction_service = request.app.state.prediction_service

    return {
        "status": "healthy",
        "service": "HealthTrack AI",
        "model_loaded": prediction_service.is_loaded,
    }
