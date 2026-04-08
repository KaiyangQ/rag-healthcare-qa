import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "documents_count" in data


def test_ask_returns_valid_response(client):
    """Ask should return a valid response structure."""
    response = client.post("/ask", json={"question": "What is Parkinson's Disease?", "top_k": 3})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert "conversation_id" in data
    assert "metrics" in data


def test_ask_creates_conversation_id(client):
    """First ask without conversation_id should create one."""
    response = client.post("/ask", json={"question": "test question"})
    data = response.json()
    assert data["conversation_id"]
