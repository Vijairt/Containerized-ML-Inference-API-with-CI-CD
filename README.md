# Containerized ML Inference API

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-multi--stage-2496ED?logo=docker&logoColor=white)
![CI](https://github.com/Vijairt/Containerized-ML-Inference-API-with-CI-CD/actions/workflows/ci.yml/badge.svg)

A production-oriented REST API that serves sentiment predictions from a lightweight, pre-trained Hugging Face model. The project demonstrates how to package machine-learning inference behind a validated FastAPI contract, collect basic inference telemetry, test the API without downloading model weights, and verify the container automatically with GitHub Actions.

The service uses [`distilbert-base-uncased-finetuned-sst-2-english`](https://huggingface.co/distilbert-base-uncased-finetuned-sst-2-english), a DistilBERT model fine-tuned for positive and negative sentiment classification.

## Features

- FastAPI application with interactive OpenAPI documentation.
- `GET /health` endpoint for container and service health checks.
- `POST /predict` endpoint for sentiment inference.
- Pydantic validation for request length and response confidence values.
- Confidence score and inference latency logging for every successful prediction.
- Lazy, cached model loading so the model is initialized once per process.
- Multi-stage Docker build that downloads model weights during image creation instead of at container startup.
- Unit tests that mock the model layer and run without a GPU or Hugging Face network access.
- GitHub Actions workflow that runs tests and verifies the Docker image builds successfully.

## Architecture and request flow

```text
Client
  |
  | POST /predict {"text": "..."}
  v
FastAPI route
  |
  | Pydantic validation
  v
Cached Hugging Face pipeline
  |
  | label + confidence
  v
Telemetry log: label, confidence, latency_ms
  |
  v
JSON response
```

The model is loaded lazily by `app/model.py` and cached with `lru_cache`. In a Docker build, the model is downloaded in the builder stage and copied into the final image through the Hugging Face cache directory. This prevents a fresh container from needing to download model files before serving its first request.

## API reference

### Health check

```http
GET /health
```

Example response:

```json
{
  "status": "ok"
}
```

### Sentiment prediction

```http
POST /predict
Content-Type: application/json
```

Request:

```json
{
  "text": "The support team resolved my issue quickly."
}
```

Response:

```json
{
  "label": "POSITIVE",
  "confidence": 0.9984,
  "latency_ms": 12.73
}
```

The exact confidence and latency values depend on the machine and model runtime. `text` must contain between 1 and 5,000 characters. Invalid requests return HTTP `422` with FastAPI validation details.

### Interactive documentation

When the API is running, open:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

## Run locally

### Requirements

- Python 3.11 or newer
- Internet access for the first local model download
- Optional: Docker Desktop for container execution

Create a virtual environment and install the dependencies:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

macOS/Linux:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the development server:

```bash
uvicorn app.main:app --reload
```

The local process downloads the model the first time a prediction is made. The download is cached by Hugging Face for later runs.

Test the running API with PowerShell:

```powershell
Invoke-RestMethod -Method Get http://localhost:8000/health

Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"text":"This API is easy to use."}'
```

Or with cURL:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"This API is easy to use."}'
```

## Run with Docker

Build the image from the repository root:

```bash
docker build -t ml-inference-api .
```

The multi-stage Dockerfile performs these steps:

1. Starts from a Python 3.11 builder image.
2. Installs the application and ML dependencies into a staged directory.
3. Downloads the sentiment model into `/opt/huggingface`.
4. Creates a smaller runtime image.
5. Copies the staged dependencies, model cache, and application code into the runtime image.

Run the container:

```bash
docker run --rm -p 8000:8000 ml-inference-api
```

The API is then available at <http://localhost:8000>. Check the containerized service:

```bash
curl http://localhost:8000/health
```

Stop the container with `Ctrl+C` if running in the foreground, or use `docker ps` and `docker stop <container-id>` for a detached container.

## Testing

Install the requirements and run:

```bash
pytest
```

The tests cover:

- A successful health check.
- A successful prediction response.
- Confidence and latency fields in the response.
- Rejection of empty prediction text.

The prediction test replaces `app.main.predict` with a mock function. As a result, tests do not download the Hugging Face model, require a GPU, or perform real inference. This keeps the test suite fast and suitable for continuous integration.

## Continuous integration

The workflow in `.github/workflows/ci.yml` runs for pushes and pull requests. It contains two jobs:

### Test job

- Checks out the repository.
- Installs Python 3.11.
- Installs `requirements.txt`.
- Runs `pytest`.

### Docker build job

- Checks out the repository.
- Builds the image with `docker build`.
- Confirms that dependency installation and build-time model caching work in a clean environment.

The Docker job requires network access to download the model from Hugging Face during the build.

## Project structure

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml              # Automated tests and Docker build
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app and routes
│   ├── model.py                # Cached Hugging Face model service
│   └── schemas.py              # Pydantic request/response models
├── tests/
│   ├── __init__.py
│   └── test_api.py             # Mocked API tests
├── .dockerignore
├── Dockerfile                  # Multi-stage production image
├── pytest.ini
├── requirements.txt
└── README.md
```

## Configuration and production notes

The model identifier is defined as `MODEL_ID` in `app/model.py`. To use another compatible text-classification model, update that identifier and confirm that the model returns a `label` and `score`.

For production deployment, consider adding authentication, request rate limiting, structured JSON logging, a metrics backend, HTTPS termination, and a process manager or orchestration platform. The included Docker image is intentionally small and focused on demonstrating the inference and CI/CD workflow.

## Troubleshooting

### The first local prediction is slow

The model must be downloaded and initialized on the first prediction when running outside Docker. Subsequent requests reuse the cached model. Docker builds download the model before the runtime image starts.

### Out-of-memory errors

The application currently runs inference on CPU. Ensure the host or container has enough memory for PyTorch and the model. Avoid starting multiple worker processes unless each worker should maintain its own model instance.

### Docker build cannot download the model

Verify that Docker has internet access and that the Hugging Face model URL is reachable. The model must be available during the builder stage because the final runtime image is designed to start without downloading it.

### Tests try to download model files

Run `pytest` from the repository root and keep the prediction dependency patch in `tests/test_api.py`. The tests intentionally mock the `predict` function exposed by `app.main`.

## License

This project is provided for educational and portfolio purposes. Review the licenses of the Hugging Face model, Transformers, PyTorch, and other dependencies before using the service commercially.
