
import logging
from contextlib import asynccontextmanager
from fastapi.encoders import jsonable_encoder
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import symptoms
from app.api.routes import health, history, predictions
from app.core.database import Database
from app.services.prediction_service import PredictionService


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize application resources."""

    prediction_service = PredictionService()
    app.state.prediction_service = prediction_service

    try:
        prediction_service.load_model()
        logger.info("HealthTrack AI model loaded successfully")
    except Exception:
        logger.exception(
            "HealthTrack AI model could not be loaded. "
            "Prediction endpoints will be unavailable."
        )

    database = Database()
    database.initialize()
    app.state.database = database

    logger.info("SQLite database initialized")

    yield

    database.close()
    logger.info("HealthTrack AI application shutting down")


app = FastAPI(
    title="HealthTrack AI",
    description="Experimental symptom-based condition suggestion API",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = exc.errors()

    empty_symptoms = any(
        error.get("loc") == ("body", "symptoms")
        and error.get("type") == "value_error"
        and str(error.get("ctx", {}).get("error"))
        == "Please enter at least one symptom"
        for error in errors
    )

    if empty_symptoms:
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Please enter at least one symptom"
            },
        )

    return JSONResponse(
        status_code=422,
        content={"detail": jsonable_encoder(errors)},
    )


@app.get("/")
def root():
    return {
        "status": "running",
        "message": "Welcome to HealthTrack AI API",
        "docs": "/docs",
    }


app.include_router(
    health.router,
    prefix="/api/v1",
)

app.include_router(
    predictions.router,
    prefix="/api/v1",
)

app.include_router(
    history.router,
    prefix="/api/v1",
)

app.include_router(symptoms.router, prefix="/api/v1")