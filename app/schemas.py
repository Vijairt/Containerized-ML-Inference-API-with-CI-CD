from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class PredictionResponse(BaseModel):
    label: str
    confidence: float = Field(..., ge=0, le=1)
    latency_ms: float = Field(..., ge=0)
