
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_latest_metrics():
    response = client.get("/metrics/latest")

    assert response.status_code == 200
    assert "timestamp" in response.json()


def test_metrics_history():
    response = client.get("/metrics/history?limit=10")

    assert response.status_code == 200
    assert response.json()["count"] <= 10


def test_metrics_summary():
    response = client.get("/metrics/summary")

    assert response.status_code == 200
    assert "total_records" in response.json()


def test_invalid_history_limit():
    response = client.get("/metrics/history?limit=0")

    assert response.status_code == 422
