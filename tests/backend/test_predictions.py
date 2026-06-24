"""
AgroAI — tests/backend/test_predictions.py
Yield prediction and planting recommendation tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.utils.database import get_db
from backend.models.database_models import Base

TEST_DB_URL = "sqlite:///./test_predictions.db"
engine      = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession  = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)
client = TestClient(app)

# ── Helper ────────────────────────────────────────────────
def _register_and_login(email="pred@test.zm"):
    client.post("/auth/register", json={
        "first_name":"Pred","last_name":"Test","email":email,
        "region":"Lusaka","farmer_type":"smallholder","password":"testpass123",
    })
    resp = client.post(
        "/auth/login",
        data={"username":email,"password":"testpass123"},
        headers={"Content-Type":"application/x-www-form-urlencoded"},
    )
    return resp.json()["access_token"]


# ── Yield Prediction Tests ────────────────────────────────
def test_yield_prediction_success():
    token   = _register_and_login("yield@test.zm")
    payload = {
        "crop_type":"maize","region":"Lusaka","farm_size":2.5,
        "rainfall_mm":750,"avg_temp":24,"soil_ph":6.2,
        "soil_moisture":55,"fertilizer_kg_ha":250,"season":"main",
    }
    resp = client.post(
        "/predictions/yield",
        json=payload,
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "predicted_kg_ha"    in data
    assert "predicted_total"    in data
    assert "confidence"         in data
    assert "feature_importance" in data
    assert "advice"             in data
    assert data["predicted_kg_ha"] > 0
    assert data["predicted_total"] == pytest.approx(data["predicted_kg_ha"] * 2.5, rel=0.01)


def test_yield_prediction_all_crops():
    token  = _register_and_login("crops@test.zm")
    crops  = ["maize","soybeans","groundnuts","sunflower","cassava"]
    for crop in crops:
        payload = {
            "crop_type":crop,"region":"Eastern","farm_size":1.0,
            "rainfall_mm":680,"avg_temp":25,"soil_ph":6.0,
            "soil_moisture":50,"fertilizer_kg_ha":200,"season":"main",
        }
        resp = client.post(
            "/predictions/yield",
            json=payload,
            headers={"Authorization":f"Bearer {token}"},
        )
        assert resp.status_code == 200, f"Failed for crop: {crop}"
        assert resp.json()["predicted_kg_ha"] > 0


def test_yield_prediction_invalid_ph():
    token   = _register_and_login("ph@test.zm")
    payload = {
        "crop_type":"maize","region":"Lusaka","farm_size":1.0,
        "rainfall_mm":700,"avg_temp":24,"soil_ph":12.0,   # invalid
        "soil_moisture":50,"fertilizer_kg_ha":200,"season":"main",
    }
    resp = client.post(
        "/predictions/yield",
        json=payload,
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_yield_prediction_unauthenticated():
    payload = {
        "crop_type":"maize","region":"Lusaka","farm_size":1.0,
        "rainfall_mm":700,"avg_temp":24,"soil_ph":6.0,
        "soil_moisture":50,"fertilizer_kg_ha":200,"season":"main",
    }
    resp = client.post("/predictions/yield", json=payload)
    assert resp.status_code == 401


def test_yield_history_empty():
    token = _register_and_login("hist@test.zm")
    resp  = client.get(
        "/predictions/yield/history",
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Planting Recommendation Tests ─────────────────────────
def test_planting_recommendation_success():
    token   = _register_and_login("plant@test.zm")
    payload = {
        "crop_type":"maize",
        "location":"Lusaka",
        "farm_size":2.0,
        "soil_type":"loam",
        "soil_ph":6.2,
        "soil_moisture":50,
    }
    resp = client.post(
        "/recommendations/planting",
        json=payload,
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "window_start"  in data
    assert "window_end"    in data
    assert "window_label"  in data
    assert "confidence"    in data
    assert "status"        in data
    assert "advice"        in data
    assert data["status"] in ("OPTIMAL","CAUTION","ALERT")
    assert 0 <= data["confidence"] <= 100


def test_planting_all_regions():
    token   = _register_and_login("regions@test.zm")
    regions = ["Lusaka","Copperbelt","Eastern","Northern","Southern","Western"]
    for region in regions:
        payload = {"crop_type":"maize","location":region}
        resp = client.post(
            "/recommendations/planting",
            json=payload,
            headers={"Authorization":f"Bearer {token}"},
        )
        assert resp.status_code == 200, f"Failed for region: {region}"


def test_planting_missing_required():
    token = _register_and_login("missing@test.zm")
    # Missing location
    resp  = client.post(
        "/recommendations/planting",
        json={"crop_type":"maize"},
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_planting_history():
    token = _register_and_login("phist@test.zm")
    # Create one recommendation first
    client.post(
        "/recommendations/planting",
        json={"crop_type":"maize","location":"Lusaka"},
        headers={"Authorization":f"Bearer {token}"},
    )
    resp = client.get(
        "/recommendations/planting/history",
        headers={"Authorization":f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["crop_type"] == "maize"
