
from fastapi.testclient import TestClient
from unittest.mock import patch
from app import app
import sqlite3

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@patch("api.routes.get_latest_metrics")
def test_latest_metrics(mock_latest):
    mock_latest.return_value = {
    "id": 1,
    "timestamp": "2026-12-16T20:00:00",
    "cpu_usage": 25.0,
    "ram_usage": 60.0,
    "disk_usage": 20.0,
    "upload_speed": 0.5,
    "download_speed": 1.2,
    "battery_percent": 79.0
}

    response = client.get("/metrics/latest")

    assert response.status_code == 200
    assert response.json()["cpu_usage"] == 25.0


@patch("api.routes.get_metrics_history")
def test_metrics_history(mock_history):
    mock_history.return_value = [
    {
        "id": 1,
        "timestamp": "2026-12-16T20:00:00",
        "cpu_usage": 20.0,
        "ram_usage": 50.0,
        "disk_usage": 25.0,
        "upload_speed": 0.5,
        "download_speed": 1.0,
        "battery_percent": 80.0
    },
    {
        "id": 2,
        "timestamp": "2026-12-16T20:01:00",
        "cpu_usage": 30.0,
        "ram_usage": 60.0,
        "disk_usage": 26.0,
        "upload_speed": 0.7,
        "download_speed": 1.5,
        "battery_percent": 79.0
    }
]

    response = client.get("/metrics/history?limit=10")

    assert response.status_code == 200
    assert response.json()["count"] == 2


@patch("api.routes.get_metrics_summary")
def test_metrics_summary(mock_summary):
    mock_summary.return_value = {
        "total_records": 100,
        "avg_cpu": 25.0
    }

    response = client.get("/metrics/summary")

    assert response.status_code == 200
    assert response.json()["total_records"] == 100


def test_invalid_history_limit():
    response = client.get("/metrics/history?limit=0")

    assert response.status_code == 422



@patch("api.routes.get_latest_metrics")
def test_latest_metrics_empty_database(mock_latest):
    mock_latest.return_value = None

    response = client.get("/metrics/latest")

    assert response.status_code == 404
    assert response.json()["detail"] == "No metrics available"


@patch("api.routes.get_metrics_history")
def test_empty_metrics_history(mock_history):
    mock_history.return_value = []

    response = client.get("/metrics/history")

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["data"] == []



@patch("api.routes.get_latest_metrics")
def test_latest_metrics_database_error(mock_latest):
    mock_latest.side_effect = sqlite3.OperationalError("Database unavailable")

    response = client.get("/metrics/latest")

    assert response.status_code == 500
    assert response.json()["detail"] == "Database error while retrieving metrics"


@patch("api.routes.get_metrics_history")
def test_metrics_history_database_error(mock_history):
    mock_history.side_effect = sqlite3.OperationalError("Database unavailable")

    response = client.get("/metrics/history")

    assert response.status_code == 500
    assert response.json()["detail"] == "Database error while retrieving metrics history"


@patch("api.routes.get_metrics_summary")
def test_metrics_summary_database_error(mock_summary):
    mock_summary.side_effect = sqlite3.OperationalError("Database unavailable")

    response = client.get("/metrics/summary")

    assert response.status_code == 500
    assert response.json()["detail"] == "Database error while retrieving metrics summary"
