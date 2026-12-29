from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app


client = TestClient(app)


def setup_module():
    init_db()


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_validation():
    response = client.post("/api/analyze", json={"resume_text": "too short"})
    assert response.status_code == 422


def test_analyze_success():
    resume = "Python FastAPI PostgreSQL developer. " * 20
    response = client.post(
        "/api/analyze",
        json={"resume_text": resume, "job_description": "Python FastAPI PostgreSQL"},
    )
    assert response.status_code == 200
    assert "ats_score" in response.json()
