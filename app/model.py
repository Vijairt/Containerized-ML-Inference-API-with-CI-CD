from functools import lru_cache
from typing import Any

MODEL_ID = "distilbert-base-uncased-finetuned-sst-2-english"


@lru_cache(maxsize=1)
def _get_pipeline() -> Any:
    from transformers import pipeline

    return pipeline("sentiment-analysis", model=MODEL_ID, device=-1)


def predict(text: str) -> tuple[str, float]:
    result = _get_pipeline()(text)[0]
    return str(result["label"]), float(result["score"])
