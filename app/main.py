import logging
from time import perf_counter

from fastapi import FastAPI

from app.model import predict
from app.schemas import PredictionRequest, PredictionResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ML Inference API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def make_prediction(request: PredictionRequest) -> PredictionResponse:
    started = perf_counter()
    label, confidence = predict(request.text)
    latency_ms = (perf_counter() - started) * 1000
    logger.info(
        "prediction label=%s confidence=%.4f latency_ms=%.2f",
        label,
        confidence,
        latency_ms,
    )
    return PredictionResponse(
        label=label,
        confidence=confidence,
        latency_ms=latency_ms,
    )
