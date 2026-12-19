"""Basic tests for the GET /health endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_ok() -> None:
    """GET /health should return HTTP 200 and the expected JSON structure."""
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "WarmthLoop API"
    assert payload["environment"] == "development"
    assert payload["version"] == "0.1.0"
    assert "timestamp" in payload
