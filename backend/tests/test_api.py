import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "UniAssist Pro" in response.json()["name"]

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_login():
    response = client.post(
        "/token",
        data={
            "username": "sarah.johnson@techedu.edu",
            "password": "demo123"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_chat_endpoint():
    # First login
    login_response = client.post(
        "/token",
        data={
            "username": "sarah.johnson@techedu.edu",
            "password": "demo123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Then chat
    response = client.post(
        "/api/chat",
        json={
            "student_id": "STU2024001",
            "message": "What is my GPA?"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert "text" in response.json()