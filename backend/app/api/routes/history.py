
from fastapi import APIRouter, HTTPException, Query, Request

from app.schemas.prediction import PredictionHistoryResponse


router = APIRouter(tags=["Prediction History"])


@router.get(
    "/history",
    response_model=PredictionHistoryResponse,
)
def get_prediction_history(
    request: Request,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Retrieve previously saved prediction results."""

    try:
        database = request.app.state.database

        items = database.get_history(
            limit=limit,
            offset=offset,
        )

        return {
            "total_returned": len(items),
            "items": items,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve prediction history",
        ) from exc

