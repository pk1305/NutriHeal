"""
tests/test_auth.py — JWT Authentication Tests
Run: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# ── In-memory SQLite for tests (no real MySQL needed) ────────
TEST_DB_URL = "sqlite:///./test_nutriheal.db"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# ── Test Data ─────────────────────────────────────────────────
TEST_USER = {
    "name": "Pooja Sharma",
    "email": "pooja@test.com",
    "password": "TestPass@123",
    "phone": "+919876543210"
}


# ── Tests ────────────────────────────────────────────────────

class TestAuth:

    def test_01_register_success(self):
        response = client.post("/api/auth/register", json=TEST_USER)
        assert response.status_code == 201, response.text
        data = response.json()
        assert "access_token" in data
        assert data["name"] == TEST_USER["name"]
        TestAuth.token = data["access_token"]
        TestAuth.user_id = data["user_id"]

    def test_02_register_duplicate_email(self):
        response = client.post("/api/auth/register", json=TEST_USER)
        assert response.status_code == 409

    def test_03_login_success(self):
        response = client.post("/api/auth/login", json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        TestAuth.token = data["access_token"]

    def test_04_login_wrong_password(self):
        response = client.post("/api/auth/login", json={
            "email": TEST_USER["email"],
            "password": "WrongPassword"
        })
        assert response.status_code == 401

    def test_05_get_me(self):
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {TestAuth.token}"}
        )
        assert response.status_code == 200
        assert response.json()["email"] == TEST_USER["email"]

    def test_06_get_me_no_token(self):
        response = client.get("/api/auth/me")
        assert response.status_code == 403  # HTTPBearer raises 403 when no token


class TestProfile:

    def setup_method(self):
        login = client.post("/api/auth/login", json={
            "email": TEST_USER["email"], "password": TEST_USER["password"]
        })
        self.headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    def test_get_profile(self):
        response = client.get("/api/users/profile", headers=self.headers)
        assert response.status_code == 200

    def test_update_profile_bmi_calc(self):
        response = client.put("/api/users/profile", headers=self.headers, json={
            "age": 28, "gender": "female",
            "height_cm": 157, "weight_kg": 55,
            "goal": "maintain"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["bmi"] == 22.3      # 55 / (1.57^2) = ~22.3
        assert data["bmi_category"] == "Normal"


class TestSymptoms:

    def setup_method(self):
        login = client.post("/api/auth/login", json={
            "email": TEST_USER["email"], "password": TEST_USER["password"]
        })
        self.headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    def test_analyze_fever(self):
        response = client.post("/api/symptoms/analyze", headers=self.headers, json={
            "symptoms": ["fever", "body ache", "fatigue", "headache"],
            "severity": 6,
            "duration_hours": 24
        })
        assert response.status_code == 200
        data = response.json()
        assert "assessment" in data
        assert len(data["assessment"]["possible_conditions"]) > 0

    def test_analyze_empty_symptoms(self):
        response = client.post("/api/symptoms/analyze", headers=self.headers, json={
            "symptoms": [], "severity": 5, "duration_hours": 10
        })
        assert response.status_code == 400

    def test_analyze_invalid_severity(self):
        response = client.post("/api/symptoms/analyze", headers=self.headers, json={
            "symptoms": ["fever"], "severity": 15, "duration_hours": 10
        })
        assert response.status_code == 400


class TestChatbot:

    def setup_method(self):
        login = client.post("/api/auth/login", json={
            "email": TEST_USER["email"], "password": TEST_USER["password"]
        })
        self.headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    def test_greeting_response(self):
        response = client.post("/api/chat/message", headers=self.headers, json={
            "message": "Hello!"
        })
        assert response.status_code == 200
        assert "reply" in response.json()

    def test_diet_question(self):
        response = client.post("/api/chat/message", headers=self.headers, json={
            "message": "What should I eat today?"
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("suggested_action") == "diet_planner"

    def test_empty_message(self):
        response = client.post("/api/chat/message", headers=self.headers, json={
            "message": "   "
        })
        assert response.status_code == 400


class TestHealthCheck:
    def test_root(self):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_health(self):
        response = client.get("/health")
        assert response.status_code == 200
