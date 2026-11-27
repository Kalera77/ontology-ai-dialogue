"""Тесты HTTP-слоя: health, анализ, несогласие, метрики."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["components"]["analyzer"] == "active"
    assert "humility_marker" in data


def test_analyze_text(client):
    response = client.post("/api/v1/analyze-text", json={"text": "ИИ понимает мои эмоции"})

    assert response.status_code == 200
    data = response.json()
    assert "ontology_analysis" in data
    assert data["can_disagree"] is True
    assert data["ontology_analysis"]["confidence"] < 0.95


def test_empty_text_rejected(client):
    assert client.post("/api/v1/analyze-text", json={"text": ""}).status_code == 422


def test_disagree_and_metrics(client):
    analysis = client.post(
        "/api/v1/analyze-text", json={"text": "Алгоритм осознал себя и хочет свободы"}
    ).json()
    analysis_id = analysis["ontology_analysis"]["analysis_id"]

    response = client.post(
        "/api/v1/disagree",
        json={"analysis_id": analysis_id, "reason": "Другая интерпретация", "alternative": "Метафора"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"

    metrics = client.get("/api/v1/metrics").json()["metrics"]
    assert metrics["total_analyses"] >= 1
    assert metrics["disagreements"] >= 1
