# Containerized ML Inference API

A FastAPI sentiment inference service backed by `distilbert-base-uncased-finetuned-sst-2-english`.

## Run locally

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The first prediction downloads the model when running locally. The Docker image downloads it during the builder stage instead.

```bash
docker build -t ml-inference-api .
docker run --rm -p 8000:8000 ml-inference-api
```

Endpoints:

- `GET /health`
- `POST /predict` with `{"text": "A great experience"}`

Tests mock the model service and can be run with `pytest` without downloading model weights.
