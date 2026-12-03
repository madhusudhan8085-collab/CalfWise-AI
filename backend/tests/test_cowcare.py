"""Comprehensive backend, database, AI prediction, and Calf Care test suite."""

from __future__ import annotations

import io
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_cowcare.db"
    monkeypatch.setenv("COWCARE_DB_PATH", str(db_file))
    from db import run_migrations
    import main

    run_migrations(db_file)
    with TestClient(main.app) as test_client:
        yield test_client


def register_and_login(client: TestClient, email: str = "farmer@example.com", name: str = "Ramesh") -> dict[str, str]:
    resp = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "secret123", "farm_name": "Nandi Farm"},
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_spa(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["model_loaded"] is True
    assert set(data["classes"]) == {"foot-and-mouth", "healthy", "lumpy"}

    html_resp = client.get("/", headers={"Accept": "text/html"})
    assert html_resp.status_code == 200
    assert "CowCare AI" in html_resp.text


def test_predict_image_and_validation(client: TestClient):
    # Valid RGB image
    img = Image.new("RGB", (224, 224), color=(120, 90, 70))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    resp = client.post("/predict", files={"file": ("cow.jpg", buf, "image/jpeg")})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["condition"] in {"foot-and-mouth", "healthy", "lumpy"}
    assert data["status"] in {"GREEN", "YELLOW", "RED"}
    assert 0 <= data["confidence"] <= 100

    # Invalid non-image file
    bad_resp = client.post("/predict", files={"file": ("notes.txt", b"not an image", "text/plain")})
    assert bad_resp.status_code == 200
    assert bad_resp.json()["success"] is False


def test_auth_and_isolation(client: TestClient):
    headers_a = register_and_login(client, "a@farm.com", "Farmer A")
    headers_b = register_and_login(client, "b@farm.com", "Farmer B")

    # Duplicate email fails
    dup = client.post(
        "/api/auth/register",
        json={"name": "Dup", "email": "a@farm.com", "password": "secret123"},
    )
    assert dup.status_code == 409

    # Wrong password fails
    bad_login = client.post("/api/auth/login", json={"email": "a@farm.com", "password": "wrong"})
    assert bad_login.status_code == 401

    # Unauthenticated request fails
    assert client.get("/api/calves").status_code == 401

    # Farmer A creates a cow; Farmer B cannot see or delete it
    cow_resp = client.post("/api/cows", json={"name": "Lakshmi", "breed": "HF Cross"}, headers=headers_a)
    assert cow_resp.status_code == 201
    cow_id = cow_resp.json()["id"]

    assert client.get("/api/cows", headers=headers_b).json() == []
    assert client.delete(f"/api/cows/{cow_id}", headers=headers_b).status_code == 404


def test_milk_calculator_stages_and_validation(client: TestClient):
    # Stage 1: Day 2 colostrum
    r1 = client.post("/api/milk-calculator", json={"weight_kg": 35, "age_days": 2, "feeding_type": "colostrum_transition"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["daily_milk_liters"] == 3.5
    assert d1["sessions_per_day"] == 3
    assert "veterinarian" in d1["disclaimer"].lower()

    # Stage 2: Day 15 early pre-weaning
    r2 = client.post("/api/milk-calculator", json={"weight_kg": 45, "age_days": 15, "feeding_type": "whole_milk"})
    assert r2.status_code == 200
    assert r2.json()["daily_milk_liters"] == 4.5
    assert r2.json()["sessions_per_day"] == 3

    # Stage 3: Day 50 step-down weaning
    r3 = client.post("/api/milk-calculator", json={"weight_kg": 60, "age_days": 50, "feeding_type": "whole_milk"})
    assert r3.status_code == 200
    assert r3.json()["daily_milk_liters"] == 3.0
    assert r3.json()["sessions_per_day"] == 2

    # Stage 4: Day 110 post-weaning
    r4 = client.post("/api/milk-calculator", json={"weight_kg": 100, "age_days": 110, "feeding_type": "whole_milk"})
    assert r4.status_code == 200
    assert r4.json()["daily_milk_liters"] == 0.0
    assert r4.json()["sessions_per_day"] == 0

    # Invalid weight
    bad = client.post("/api/milk-calculator", json={"weight_kg": -5, "age_days": 10})
    assert bad.status_code == 422


def test_calf_age_weights_feeding_reminders_health_workflow(client: TestClient):
    headers = register_and_login(client)
    dob = (date.today() - timedelta(days=20)).isoformat()

    # 1. Register calf
    calf_resp = client.post(
        "/api/calves",
        json={
            "name": "Gauri",
            "tag_id": "KA-01",
            "dob": dob,
            "gender": "Female",
            "breed": "Jersey Cross",
            "birth_weight_kg": 30.0,
            "mother_name": "Lakshmi",
            "notes": "Healthy birth",
        },
        headers=headers,
    )
    assert calf_resp.status_code == 201, calf_resp.text
    calf = calf_resp.json()
    assert calf["age"]["age_days"] == 20
    assert "week" in calf["age"]["display"]
    calf_id = calf["id"]

    # Future DOB rejected
    future_dob = (date.today() + timedelta(days=2)).isoformat()
    bad_calf = client.post(
        "/api/calves",
        json={"name": "Future", "dob": future_dob, "gender": "Male", "birth_weight_kg": 32},
        headers=headers,
    )
    assert bad_calf.status_code == 400

    # 2. Weight & Growth Monitoring
    w_date = (date.today() - timedelta(days=5)).isoformat()
    w_resp = client.post(
        f"/api/calves/{calf_id}/weights",
        json={"recorded_date": w_date, "weight_kg": 39.0, "notes": "Good gain"},
        headers=headers,
    )
    assert w_resp.status_code == 201
    growth = w_resp.json()
    assert growth["latest_weight_kg"] == 39.0
    assert growth["total_gain_kg"] == 9.0
    assert growth["overall_adg_kg_per_day"] == 0.6

    # 3. Feeding Management
    today_str = date.today().isoformat()
    f_resp = client.post(
        "/api/feedings",
        json={
            "calf_id": calf_id,
            "feeding_date": today_str,
            "session": "Morning",
            "planned_liters": 1.5,
            "status": "Planned",
        },
        headers=headers,
    )
    assert f_resp.status_code == 201
    feed_id = f_resp.json()["id"]

    upd_feed = client.put(
        f"/api/feedings/{feed_id}",
        json={"status": "Completed", "actual_liters": 1.5},
        headers=headers,
    )
    assert upd_feed.status_code == 200
    assert upd_feed.json()["status"] == "Completed"

    # 4. Automatic Reminders (must start uncompleted!)
    rems = client.get("/api/reminders", headers=headers).json()
    assert len(rems) == 4
    assert all(r["is_completed"] == 0 for r in rems)

    rem_id = rems[0]["id"]
    toggled = client.patch(f"/api/reminders/{rem_id}/toggle", headers=headers).json()
    assert toggled["is_completed"] == 1

    # 5. Health Records
    hr_resp = client.post(
        "/api/health-records",
        json={
            "calf_id": calf_id,
            "record_date": today_str,
            "record_type": "Vaccination",
            "title": "Starter Vaccine",
            "medication": "Vaccine X",
            "vet_name": "Dr. Kumar",
        },
        headers=headers,
    )
    assert hr_resp.status_code == 201
    hrs = client.get("/api/health-records", headers=headers).json()
    assert "not replace professional veterinary diagnosis" in hrs["disclaimer"].lower()
    assert len(hrs["records"]) == 1

    # 6. Dashboard summary
    dash = client.get("/api/dashboard", headers=headers).json()
    assert dash["calf_count"] == 1
    assert dash["pending_reminders"] == 3
    assert dash["today_feedings"]["completed"] == 1
