import pytest
from fastapi.testclient import TestClient
from app.main import app

# Uses global TestClient for health (no DB needed)
_client = TestClient(app)


def test_health_returns_ok():
    response = _client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "service" in data
