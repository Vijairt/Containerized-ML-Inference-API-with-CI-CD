from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_returns_prediction_and_telemetry(monkeypatch) -> None:
    monkeypatch.setattr(main, "predict", lambda text: ("POSITIVE", 0.9876))

    response = client.post("/predict", json={"text": "This is excellent."})
    body = response.json()

    assert response.status_code == 200
    assert body["label"] == "POSITIVE"
    assert body["confidence"] == 0.9876
    assert body["latency_ms"] >= 0


def test_predict_rejects_empty_text() -> None:
    response = client.post("/predict", json={"text": ""})

    assert response.status_code == 422
