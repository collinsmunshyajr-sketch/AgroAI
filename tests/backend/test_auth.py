"""
AgroAI — tests/backend/test_auth.py
Authentication endpoint tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.utils.database import get_db
from backend.models.database_models import Base

# ── In-memory SQLite for tests ────────────────────────────
TEST_DB_URL = "sqlite:///./test_agroai.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)

client = TestClient(app)


# ── Test Data ─────────────────────────────────────────────
TEST_USER = {
    "first_name":  "Test",
    "last_name":   "Farmer",
    "email":       "test@agroai.zm",
    "phone":       "+260971234567",
    "region":      "Lusaka",
    "farmer_type": "smallholder",
    "password":    "testpass123",
    "sms_opt_in":  False,
}


# ── Registration Tests ────────────────────────────────────
def test_register_success():
    response = client.post("/auth/register", json=TEST_USER)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == TEST_USER["email"]
    assert data["user"]["first_name"] == TEST_USER["first_name"]


def test_register_duplicate_email():
    # Register first time
    client.post("/auth/register", json=TEST_USER)
    # Register second time with same email
    response = client.post("/auth/register", json=TEST_USER)
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_register_invalid_farmer_type():
    bad_user = {**TEST_USER, "email": "other@test.zm", "farmer_type": "invalid"}
    response = client.post("/auth/register", json=bad_user)
    assert response.status_code == 422   # Validation error


def test_register_short_password():
    bad_user = {**TEST_USER, "email": "short@test.zm", "password": "short"}
    response = client.post("/auth/register", json=bad_user)
    assert response.status_code == 422


# ── Login Tests ───────────────────────────────────────────
def test_login_success():
    # Ensure user exists
    client.post("/auth/register", json={**TEST_USER, "email": "login@test.zm"})

    response = client.post(
        "/auth/login",
        data={"username": "login@test.zm", "password": TEST_USER["password"]},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password():
    client.post("/auth/register", json={**TEST_USER, "email": "wrongpw@test.zm"})
    response = client.post(
        "/auth/login",
        data={"username": "wrongpw@test.zm", "password": "wrongpassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 401


def test_login_nonexistent_email():
    response = client.post(
        "/auth/login",
        data={"username": "nobody@test.zm", "password": "anypassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 401


# ── Protected Endpoint Tests ──────────────────────────────
def _get_token(email="me@test.zm"):
    client.post("/auth/register", json={**TEST_USER, "email": email})
    resp = client.post(
        "/auth/login",
        data={"username": email, "password": TEST_USER["password"]},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return resp.json()["access_token"]


def test_get_me():
    token    = _get_token("me2@test.zm")
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me2@test.zm"
    assert "hashed_pw" not in data


def test_get_me_no_token():
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_me_invalid_token():
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert response.status_code == 401


# ── Health Check ──────────────────────────────────────────
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
