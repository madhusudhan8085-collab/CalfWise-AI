"""CowCare AI & Calf Care Management System — FastAPI Backend."""

from __future__ import annotations

import io
import os
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, File, HTTPException, Query, Request, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models, transforms

from auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from calf_care import (
    HEALTH_RECORD_DISCLAIMER,
    build_default_reminders,
    build_growth_summary,
    calculate_age,
    calculate_milk_requirement,
    parse_iso_date,
)
from db import db_session, run_migrations

# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
MODEL_PATH = BASE_DIR / "cowcare_model.pth"
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ==========================================================
# LOAD TRAINED MODEL
# ==========================================================

print("Loading CowCare AI model...")

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=True)
classes: list[str] = checkpoint["classes"]

model = models.mobilenet_v3_small(weights=None)
model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
model.load_state_dict(checkpoint["model"])
model = model.to(DEVICE)
model.eval()

print("CowCare AI model loaded successfully.")
print("Classes:", classes)
print("Device:", DEVICE)

transform = transforms.Compose(
    [
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_status(condition: str) -> tuple[str, str]:
    cond = condition.lower()
    if cond == "healthy":
        return ("GREEN", "No obvious signs detected. Continue normal monitoring.")
    if cond == "lumpy":
        return ("RED", "Possible lumpy skin disease detected. Veterinary evaluation is recommended.")
    if cond == "foot-and-mouth":
        return ("RED", "Possible foot-and-mouth disease detected. Veterinary evaluation is recommended.")
    return ("YELLOW", "Possible concern detected. Veterinary evaluation is recommended.")


# ==========================================================
# PYDANTIC SCHEMAS
# ==========================================================


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=150)
    password: str = Field(..., min_length=6, max_length=128)
    phone: str = Field(default="", max_length=30)
    farm_name: str = Field(default="", max_length=120)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=1, max_length=128)


class CowPayload(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    breed: str = Field(default="", max_length=100)
    age: str = Field(default="", max_length=60)
    notes: str = Field(default="", max_length=1000)


class ScreeningPayload(BaseModel):
    cow_id: str = Field(default="", max_length=80)
    calf_id: str = Field(default="", max_length=80)
    animal_name: str = Field(..., min_length=1, max_length=100)
    condition: str = Field(..., min_length=1, max_length=100)
    confidence: float | None = None
    status: str = Field(..., min_length=1, max_length=40)
    message: str = Field(default="", max_length=500)


class CalfPayload(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    tag_id: str = Field(default="", max_length=60)
    dob: str = Field(..., min_length=10, max_length=10)
    gender: str = Field(..., pattern="^(Female|Male)$")
    breed: str = Field(default="", max_length=100)
    birth_weight_kg: float = Field(..., gt=0, le=150)
    mother_name: str = Field(default="", max_length=100)
    notes: str = Field(default="", max_length=1000)
    create_default_reminders: bool = True


class MilkCalculatorRequest(BaseModel):
    weight_kg: float = Field(..., gt=0, le=350)
    age_days: int | None = Field(default=None, ge=0, le=1825)
    dob: str | None = Field(default=None, max_length=10)
    feeding_type: str = Field(default="whole_milk", max_length=40)


class WeightRecordPayload(BaseModel):
    recorded_date: str = Field(..., min_length=10, max_length=10)
    weight_kg: float = Field(..., gt=0, le=1500)
    notes: str = Field(default="", max_length=500)


class FeedingPayload(BaseModel):
    calf_id: str = Field(..., min_length=1, max_length=80)
    feeding_date: str = Field(..., min_length=10, max_length=10)
    session: str = Field(..., pattern="^(Morning|Afternoon|Evening)$")
    planned_liters: float = Field(..., ge=0, le=30)
    actual_liters: float | None = Field(default=None, ge=0, le=30)
    feed_type: str = Field(default="whole_milk", max_length=40)
    status: str = Field(default="Planned", pattern="^(Planned|Completed|Skipped)$")
    notes: str = Field(default="", max_length=500)


class FeedingUpdatePayload(BaseModel):
    planned_liters: float | None = Field(default=None, ge=0, le=30)
    actual_liters: float | None = Field(default=None, ge=0, le=30)
    status: str | None = Field(default=None, pattern="^(Planned|Completed|Skipped)$")
    notes: str | None = Field(default=None, max_length=500)


class ReminderPayload(BaseModel):
    calf_id: str = Field(default="", max_length=80)
    category: str = Field(..., pattern="^(Feeding|Weight|Vaccination|Deworming|Health Checkup)$")
    title: str = Field(..., min_length=1, max_length=160)
    due_date: str = Field(..., min_length=10, max_length=10)
    due_time: str = Field(default="", max_length=20)
    notes: str = Field(default="", max_length=500)


class HealthRecordPayload(BaseModel):
    calf_id: str = Field(..., min_length=1, max_length=80)
    record_date: str = Field(..., min_length=10, max_length=10)
    record_type: str = Field(..., pattern="^(Observation|Symptom|Vaccination|Medication|Vet Visit)$")
    title: str = Field(..., min_length=1, max_length=160)
    symptoms: str = Field(default="", max_length=500)
    medication: str = Field(default="", max_length=300)
    dosage: str = Field(default="", max_length=150)
    vet_name: str = Field(default="", max_length=120)
    notes: str = Field(default="", max_length=1000)


class LocalImportPayload(BaseModel):
    cows: list[dict[str, Any]] = Field(default_factory=list)
    history: list[dict[str, Any]] = Field(default_factory=list)


# ==========================================================
# APP LIFESPAN & MIDDLEWARE
# ==========================================================


@asynccontextmanager
async def lifespan(_app: FastAPI):
    run_migrations()
    yield


app = FastAPI(
    title="CowCare AI & Calf Care API",
    version="2.0.0",
    lifespan=lifespan,
)

raw_origins = os.getenv("ALLOWED_ORIGINS", "*").strip()
allowed_origins = [o.strip().rstrip("/") for o in raw_origins.split(",") if o.strip()] if raw_origins and raw_origins != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# ==========================================================
# HEALTH & AI PREDICTION ENDPOINTS
# ==========================================================


@app.get("/health")
@app.get("/api/health")
def health():
    return {
        "ok": True,
        "model_loaded": True,
        "classes": classes,
        "device": DEVICE,
        "database": "sqlite",
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        if not file.filename:
            return {"success": False, "message": "Please select an image."}

        image_bytes = await file.read()
        if not image_bytes:
            return {"success": False, "message": "The uploaded image is empty."}
        if len(image_bytes) > MAX_IMAGE_BYTES:
            return {"success": False, "message": "Image is too large. Maximum allowed size is 10 MB."}

        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except (UnidentifiedImageError, OSError):
            return {"success": False, "message": "Please upload a valid JPG, PNG, or WEBP cow image."}

        image_tensor = transform(image).unsqueeze(0).to(DEVICE)

        with torch.no_grad():
            output = model(image_tensor)
            probabilities = F.softmax(output, dim=1)
            confidence, prediction = probabilities.max(1)

        condition = classes[prediction.item()]
        confidence_value = confidence.item() * 100
        status_code, message = get_status(condition)

        return {
            "success": True,
            "cow_detected": True,
            "condition": condition,
            "confidence": round(confidence_value, 2),
            "status": status_code,
            "message": message,
        }
    except Exception as exc:
        print("Prediction error:", str(exc))
        return {"success": False, "message": "Image analysis failed. Please try again."}
    finally:
        await file.close()


# ==========================================================
# AUTHENTICATION ENDPOINTS
# ==========================================================


@app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    email = payload.email.strip().lower()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")

    user_id = str(uuid.uuid4())
    created_at = now_iso()
    pw_hash = hash_password(payload.password)

    with db_session() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="An account with this email already exists.")
        conn.execute(
            """
            INSERT INTO users (id, name, email, phone, farm_name, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, payload.name.strip(), email, payload.phone.strip(), payload.farm_name.strip(), pw_hash, created_at),
        )

    token = create_access_token(user_id, email)
    return {
        "token": token,
        "user": {
            "id": user_id,
            "name": payload.name.strip(),
            "email": email,
            "phone": payload.phone.strip(),
            "farm_name": payload.farm_name.strip(),
        },
    }


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    email = payload.email.strip().lower()
    with db_session() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user["id"], user["email"])
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "phone": user["phone"],
            "farm_name": user["farm_name"],
        },
    }


@app.get("/api/auth/me")
def me(current_user: dict[str, Any] = Depends(get_current_user)):
    with db_session() as conn:
        user = conn.execute(
            "SELECT id, name, email, phone, farm_name, created_at FROM users WHERE id = ?",
            (current_user["sub"],),
        ).fetchone()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return dict(user)


# ==========================================================
# DASHBOARD SUMMARY ENDPOINT
# ==========================================================


@app.get("/api/dashboard")
def get_dashboard(current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    today_str = date.today().isoformat()
    with db_session() as conn:
        cow_count = conn.execute("SELECT COUNT(*) FROM cows WHERE user_id = ?", (uid,)).fetchone()[0]
        calves_rows = conn.execute("SELECT * FROM calves WHERE user_id = ? ORDER BY dob DESC", (uid,)).fetchall()
        pending_reminders = conn.execute(
            "SELECT COUNT(*) FROM reminders WHERE user_id = ? AND is_completed = 0", (uid,)
        ).fetchone()[0]
        overdue_reminders = conn.execute(
            "SELECT COUNT(*) FROM reminders WHERE user_id = ? AND is_completed = 0 AND due_date < ?",
            (uid, today_str),
        ).fetchone()[0]
        today_feedings = conn.execute(
            "SELECT status, COUNT(*) AS cnt FROM feeding_records WHERE user_id = ? AND feeding_date = ? GROUP BY status",
            (uid, today_str),
        ).fetchall()
        recent_screenings = conn.execute(
            "SELECT * FROM screenings WHERE user_id = ? ORDER BY created_at DESC LIMIT 5", (uid,)
        ).fetchall()

    calves_summary = []
    for row in calves_rows[:5]:
        age_info = calculate_age(row["dob"])
        calves_summary.append(
            {
                "id": row["id"],
                "name": row["name"],
                "dob": row["dob"],
                "gender": row["gender"],
                "breed": row["breed"],
                "age": age_info,
            }
        )

    feeding_counts = {r["status"]: r["cnt"] for r in today_feedings}
    return {
        "cow_count": cow_count,
        "calf_count": len(calves_rows),
        "pending_reminders": pending_reminders,
        "overdue_reminders": overdue_reminders,
        "today_feedings": {
            "planned": feeding_counts.get("Planned", 0),
            "completed": feeding_counts.get("Completed", 0),
            "skipped": feeding_counts.get("Skipped", 0),
        },
        "calves": calves_summary,
        "recent_screenings": [dict(r) for r in recent_screenings],
    }


# ==========================================================
# COWS & SCREENING HISTORY ENDPOINTS
# ==========================================================


@app.get("/api/cows")
def list_cows(current_user: dict[str, Any] = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM cows WHERE user_id = ? ORDER BY created_at DESC",
            (current_user["sub"],),
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/cows", status_code=status.HTTP_201_CREATED)
def create_cow(payload: CowPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Cow name is required.")

    cow_id = str(uuid.uuid4())
    ts = now_iso()
    with db_session() as conn:
        dup = conn.execute(
            "SELECT id FROM cows WHERE user_id = ? AND LOWER(name) = LOWER(?)", (uid, name)
        ).fetchone()
        if dup:
            raise HTTPException(status_code=409, detail=f"A cow named '{name}' already exists.")
        conn.execute(
            """
            INSERT INTO cows (id, user_id, name, breed, age, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (cow_id, uid, name, payload.breed.strip(), payload.age.strip(), payload.notes.strip(), ts, ts),
        )
        row = conn.execute("SELECT * FROM cows WHERE id = ?", (cow_id,)).fetchone()
    return dict(row)


@app.put("/api/cows/{cow_id}")
def update_cow(cow_id: str, payload: CowPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Cow name is required.")
    with db_session() as conn:
        existing = conn.execute("SELECT * FROM cows WHERE id = ? AND user_id = ?", (cow_id, uid)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Cow not found.")
        conn.execute(
            """
            UPDATE cows SET name = ?, breed = ?, age = ?, notes = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (name, payload.breed.strip(), payload.age.strip(), payload.notes.strip(), now_iso(), cow_id, uid),
        )
        row = conn.execute("SELECT * FROM cows WHERE id = ?", (cow_id,)).fetchone()
    return dict(row)


@app.delete("/api/cows/{cow_id}")
def delete_cow(cow_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute("SELECT id FROM cows WHERE id = ? AND user_id = ?", (cow_id, uid)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Cow not found.")
        conn.execute("DELETE FROM screenings WHERE cow_id = ? AND user_id = ?", (cow_id, uid))
        conn.execute("DELETE FROM cows WHERE id = ? AND user_id = ?", (cow_id, uid))
    return {"deleted": True, "id": cow_id}


@app.get("/api/screenings")
def list_screenings(current_user: dict[str, Any] = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM screenings WHERE user_id = ? ORDER BY created_at DESC",
            (current_user["sub"],),
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/screenings", status_code=status.HTTP_201_CREATED)
def create_screening(payload: ScreeningPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    animal_name = payload.animal_name.strip()
    ts = now_iso()
    screening_id = str(uuid.uuid4())
    cow_id = payload.cow_id.strip()

    with db_session() as conn:
        if not cow_id and not payload.calf_id.strip():
            cow = conn.execute(
                "SELECT id FROM cows WHERE user_id = ? AND LOWER(name) = LOWER(?)", (uid, animal_name)
            ).fetchone()
            if cow:
                cow_id = cow["id"]
            else:
                cow_id = str(uuid.uuid4())
                conn.execute(
                    """
                    INSERT INTO cows (id, user_id, name, breed, age, notes, created_at, updated_at)
                    VALUES (?, ?, ?, '', '', '', ?, ?)
                    """,
                    (cow_id, uid, animal_name, ts, ts),
                )

        conn.execute(
            """
            INSERT INTO screenings (id, user_id, cow_id, calf_id, animal_name, condition, confidence, status, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                screening_id,
                uid,
                cow_id,
                payload.calf_id.strip(),
                animal_name,
                payload.condition.strip(),
                payload.confidence,
                payload.status.strip(),
                payload.message.strip(),
                ts,
            ),
        )
        if cow_id:
            conn.execute(
                """
                UPDATE cows
                SET latest_status = ?, latest_condition = ?, latest_confidence = ?, latest_message = ?, last_checked = ?, updated_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    payload.status.strip(),
                    payload.condition.strip(),
                    payload.confidence,
                    payload.message.strip(),
                    ts,
                    ts,
                    cow_id,
                    uid,
                ),
            )
        row = conn.execute("SELECT * FROM screenings WHERE id = ?", (screening_id,)).fetchone()
    return dict(row)


@app.delete("/api/screenings/{screening_id}")
def delete_screening(screening_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT * FROM screenings WHERE id = ? AND user_id = ?", (screening_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Screening record not found.")
        conn.execute("DELETE FROM screenings WHERE id = ? AND user_id = ?", (screening_id, uid))
        cow_id = existing["cow_id"]
        if cow_id:
            latest = conn.execute(
                "SELECT * FROM screenings WHERE cow_id = ? AND user_id = ? ORDER BY created_at DESC LIMIT 1",
                (cow_id, uid),
            ).fetchone()
            if latest:
                conn.execute(
                    """
                    UPDATE cows
                    SET latest_status = ?, latest_condition = ?, latest_confidence = ?, latest_message = ?, last_checked = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        latest["status"],
                        latest["condition"],
                        latest["confidence"],
                        latest["message"],
                        latest["created_at"],
                        cow_id,
                        uid,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE cows
                    SET latest_status = '', latest_condition = '', latest_confidence = NULL, latest_message = '', last_checked = ''
                    WHERE id = ? AND user_id = ?
                    """,
                    (cow_id, uid),
                )
    return {"deleted": True, "id": screening_id}


@app.post("/api/import-local")
def import_local_data(payload: LocalImportPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    """Import legacy localStorage cows and history into the user's SQLite account."""
    uid = current_user["sub"]
    imported_cows = 0
    imported_history = 0
    ts = now_iso()

    with db_session() as conn:
        name_to_id: dict[str, str] = {}
        existing_cows = conn.execute("SELECT id, name FROM cows WHERE user_id = ?", (uid,)).fetchall()
        for c in existing_cows:
            name_to_id[c["name"].lower()] = c["id"]

        for item in payload.cows:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            if name.lower() in name_to_id:
                continue
            cid = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO cows (id, user_id, name, breed, age, notes, latest_status, latest_condition, latest_confidence, latest_message, last_checked, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cid,
                    uid,
                    name,
                    str(item.get("breed", "")).strip(),
                    str(item.get("age", "")).strip(),
                    str(item.get("notes", "")).strip(),
                    str(item.get("latestStatus", "")).strip(),
                    str(item.get("latestCondition", "")).strip(),
                    item.get("latestConfidence"),
                    str(item.get("latestMessage", "")).strip(),
                    str(item.get("lastChecked", "")).strip(),
                    str(item.get("createdAt") or ts),
                    ts,
                ),
            )
            name_to_id[name.lower()] = cid
            imported_cows += 1

        for rec in payload.history:
            animal_name = str(rec.get("cowName", "")).strip() or "Unnamed Cow"
            cow_id = name_to_id.get(animal_name.lower(), "")
            created_at = str(rec.get("date") or ts)
            dup = conn.execute(
                "SELECT id FROM screenings WHERE user_id = ? AND animal_name = ? AND created_at = ?",
                (uid, animal_name, created_at),
            ).fetchone()
            if dup:
                continue
            conn.execute(
                """
                INSERT INTO screenings (id, user_id, cow_id, calf_id, animal_name, condition, confidence, status, message, created_at)
                VALUES (?, ?, ?, '', ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    uid,
                    cow_id,
                    animal_name,
                    str(rec.get("condition", "")),
                    rec.get("confidence"),
                    str(rec.get("status", "NOT_CLEAR")),
                    str(rec.get("message", "")),
                    created_at,
                ),
            )
            imported_history += 1

    return {"imported_cows": imported_cows, "imported_history": imported_history}


# ==========================================================
# CALF REGISTRATION & PROFILE MANAGEMENT
# ==========================================================


def _enrich_calf(conn, calf_row) -> dict[str, Any]:
    calf = dict(calf_row)
    calf["age"] = calculate_age(calf["dob"])
    weights = conn.execute(
        "SELECT * FROM weight_records WHERE calf_id = ? ORDER BY recorded_date ASC",
        (calf["id"],),
    ).fetchall()
    weight_list = [dict(w) for w in weights]
    calf["growth"] = build_growth_summary(calf, weight_list)
    latest_w = weight_list[-1]["weight_kg"] if weight_list else calf["birth_weight_kg"]
    calf["current_weight_kg"] = latest_w
    calf["milk_recommendation"] = calculate_milk_requirement(
        weight_kg=float(latest_w),
        age_days=calf["age"]["age_days"],
        feeding_type="whole_milk",
    )
    return calf


@app.get("/api/calves")
def list_calves(current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM calves WHERE user_id = ? ORDER BY dob DESC, created_at DESC",
            (uid,),
        ).fetchall()
        return [_enrich_calf(conn, r) for r in rows]


@app.post("/api/calves", status_code=status.HTTP_201_CREATED)
def create_calf(payload: CalfPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Calf name is required.")

    try:
        calculate_age(payload.dob)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    calf_id = str(uuid.uuid4())
    ts = now_iso()

    with db_session() as conn:
        dup = conn.execute(
            "SELECT id FROM calves WHERE user_id = ? AND LOWER(name) = LOWER(?) AND dob = ?",
            (uid, name, payload.dob),
        ).fetchone()
        if dup:
            raise HTTPException(status_code=409, detail=f"Calf '{name}' with DOB {payload.dob} is already registered.")

        conn.execute(
            """
            INSERT INTO calves (id, user_id, name, tag_id, dob, gender, breed, birth_weight_kg, mother_name, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                calf_id,
                uid,
                name,
                payload.tag_id.strip(),
                payload.dob,
                payload.gender,
                payload.breed.strip(),
                round(payload.birth_weight_kg, 2),
                payload.mother_name.strip(),
                payload.notes.strip(),
                ts,
                ts,
            ),
        )

        if payload.create_default_reminders:
            for rem in build_default_reminders(calf_id, name, payload.dob):
                conn.execute(
                    """
                    INSERT INTO reminders (id, user_id, calf_id, category, title, due_date, due_time, notes, is_completed, completed_at, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, '', ?)
                    """,
                    (
                        str(uuid.uuid4()),
                        uid,
                        rem["calf_id"],
                        rem["category"],
                        rem["title"],
                        rem["due_date"],
                        rem["due_time"],
                        rem["notes"],
                        ts,
                    ),
                )

        row = conn.execute("SELECT * FROM calves WHERE id = ?", (calf_id,)).fetchone()
        return _enrich_calf(conn, row)


@app.get("/api/calves/{calf_id}")
def get_calf(calf_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        row = conn.execute("SELECT * FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Calf not found.")
        return _enrich_calf(conn, row)


@app.put("/api/calves/{calf_id}")
def update_calf(calf_id: str, payload: CalfPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Calf name is required.")
    try:
        calculate_age(payload.dob)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    with db_session() as conn:
        existing = conn.execute("SELECT id FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Calf not found.")
        conn.execute(
            """
            UPDATE calves
            SET name = ?, tag_id = ?, dob = ?, gender = ?, breed = ?, birth_weight_kg = ?, mother_name = ?, notes = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                name,
                payload.tag_id.strip(),
                payload.dob,
                payload.gender,
                payload.breed.strip(),
                round(payload.birth_weight_kg, 2),
                payload.mother_name.strip(),
                payload.notes.strip(),
                now_iso(),
                calf_id,
                uid,
            ),
        )
        row = conn.execute("SELECT * FROM calves WHERE id = ?", (calf_id,)).fetchone()
        return _enrich_calf(conn, row)


@app.delete("/api/calves/{calf_id}")
def delete_calf(calf_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute("SELECT id FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Calf not found.")
        conn.execute("DELETE FROM reminders WHERE calf_id = ? AND user_id = ?", (calf_id, uid))
        conn.execute("DELETE FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid))
    return {"deleted": True, "id": calf_id}


# ==========================================================
# SMART MILK REQUIREMENT CALCULATOR
# ==========================================================


@app.post("/api/milk-calculator")
def milk_calculator(payload: MilkCalculatorRequest):
    try:
        if payload.dob:
            age_info = calculate_age(payload.dob)
            age_days = age_info["age_days"]
        elif payload.age_days is not None:
            age_days = payload.age_days
        else:
            raise ValueError("Please provide either calf age (in days) or date of birth.")

        return calculate_milk_requirement(
            weight_kg=payload.weight_kg,
            age_days=age_days,
            feeding_type=payload.feeding_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ==========================================================
# WEIGHT & GROWTH MONITORING
# ==========================================================


@app.get("/api/calves/{calf_id}/weights")
def list_weights(calf_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        calf = conn.execute("SELECT * FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid)).fetchone()
        if not calf:
            raise HTTPException(status_code=404, detail="Calf not found.")
        rows = conn.execute(
            "SELECT * FROM weight_records WHERE calf_id = ? AND user_id = ? ORDER BY recorded_date ASC",
            (calf_id, uid),
        ).fetchall()
        return build_growth_summary(dict(calf), [dict(r) for r in rows])


@app.post("/api/calves/{calf_id}/weights", status_code=status.HTTP_201_CREATED)
def add_weight(
    calf_id: str,
    payload: WeightRecordPayload,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    uid = current_user["sub"]
    try:
        rec_date = parse_iso_date(payload.recorded_date, "recorded_date")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if rec_date > date.today():
        raise HTTPException(status_code=400, detail="Weight record date cannot be in the future.")

    with db_session() as conn:
        calf = conn.execute("SELECT * FROM calves WHERE id = ? AND user_id = ?", (calf_id, uid)).fetchone()
        if not calf:
            raise HTTPException(status_code=404, detail="Calf not found.")
        dob = parse_iso_date(calf["dob"], "dob")
        if rec_date < dob:
            raise HTTPException(status_code=400, detail="Weight record date cannot be before the calf's date of birth.")

        weight_id = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO weight_records (id, user_id, calf_id, recorded_date, weight_kg, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (weight_id, uid, calf_id, rec_date.isoformat(), round(payload.weight_kg, 2), payload.notes.strip(), now_iso()),
        )
        rows = conn.execute(
            "SELECT * FROM weight_records WHERE calf_id = ? AND user_id = ? ORDER BY recorded_date ASC",
            (calf_id, uid),
        ).fetchall()
        return build_growth_summary(dict(calf), [dict(r) for r in rows])


@app.delete("/api/weights/{weight_id}")
def delete_weight(weight_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM weight_records WHERE id = ? AND user_id = ?", (weight_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Weight record not found.")
        conn.execute("DELETE FROM weight_records WHERE id = ? AND user_id = ?", (weight_id, uid))
    return {"deleted": True, "id": weight_id}


# ==========================================================
# FEEDING MANAGEMENT
# ==========================================================


@app.get("/api/feedings")
def list_feedings(
    calf_id: str | None = Query(default=None),
    feeding_date: str | None = Query(default=None),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    uid = current_user["sub"]
    query = """
        SELECT f.*, c.name AS calf_name
        FROM feeding_records f
        JOIN calves c ON f.calf_id = c.id
        WHERE f.user_id = ?
    """
    params: list[Any] = [uid]
    if calf_id:
        query += " AND f.calf_id = ?"
        params.append(calf_id)
    if feeding_date:
        query += " AND f.feeding_date = ?"
        params.append(feeding_date)
    query += " ORDER BY f.feeding_date DESC, CASE f.session WHEN 'Morning' THEN 1 WHEN 'Afternoon' THEN 2 ELSE 3 END"
    with db_session() as conn:
        rows = conn.execute(query, tuple(params)).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/feedings", status_code=status.HTTP_201_CREATED)
def create_or_update_feeding(payload: FeedingPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    try:
        f_date = parse_iso_date(payload.feeding_date, "feeding_date").isoformat()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    ts = now_iso()
    completed_at = ts if payload.status == "Completed" else ""

    with db_session() as conn:
        calf = conn.execute("SELECT id FROM calves WHERE id = ? AND user_id = ?", (payload.calf_id, uid)).fetchone()
        if not calf:
            raise HTTPException(status_code=404, detail="Calf not found.")

        existing = conn.execute(
            """
            SELECT id FROM feeding_records
            WHERE user_id = ? AND calf_id = ? AND feeding_date = ? AND session = ?
            """,
            (uid, payload.calf_id, f_date, payload.session),
        ).fetchone()

        if existing:
            feeding_id = existing["id"]
            conn.execute(
                """
                UPDATE feeding_records
                SET planned_liters = ?, actual_liters = ?, feed_type = ?, status = ?, notes = ?, completed_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    round(payload.planned_liters, 2),
                    round(payload.actual_liters, 2) if payload.actual_liters is not None else None,
                    payload.feed_type,
                    payload.status,
                    payload.notes.strip(),
                    completed_at,
                    feeding_id,
                    uid,
                ),
            )
        else:
            feeding_id = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO feeding_records
                (id, user_id, calf_id, feeding_date, session, planned_liters, actual_liters, feed_type, status, notes, completed_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    feeding_id,
                    uid,
                    payload.calf_id,
                    f_date,
                    payload.session,
                    round(payload.planned_liters, 2),
                    round(payload.actual_liters, 2) if payload.actual_liters is not None else None,
                    payload.feed_type,
                    payload.status,
                    payload.notes.strip(),
                    completed_at,
                    ts,
                ),
            )

        row = conn.execute(
            """
            SELECT f.*, c.name AS calf_name
            FROM feeding_records f JOIN calves c ON f.calf_id = c.id
            WHERE f.id = ?
            """,
            (feeding_id,),
        ).fetchone()
    return dict(row)


@app.put("/api/feedings/{feeding_id}")
def update_feeding(
    feeding_id: str,
    payload: FeedingUpdatePayload,
    current_user: dict[str, Any] = Depends(get_current_user),
):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT * FROM feeding_records WHERE id = ? AND user_id = ?", (feeding_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Feeding record not found.")

        new_status = payload.status or existing["status"]
        new_planned = round(payload.planned_liters, 2) if payload.planned_liters is not None else existing["planned_liters"]
        new_actual = (
            round(payload.actual_liters, 2)
            if payload.actual_liters is not None
            else (new_planned if new_status == "Completed" and existing["actual_liters"] is None else existing["actual_liters"])
        )
        new_notes = payload.notes.strip() if payload.notes is not None else existing["notes"]
        completed_at = now_iso() if new_status == "Completed" else ""

        conn.execute(
            """
            UPDATE feeding_records
            SET planned_liters = ?, actual_liters = ?, status = ?, notes = ?, completed_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_planned, new_actual, new_status, new_notes, completed_at, feeding_id, uid),
        )
        row = conn.execute(
            """
            SELECT f.*, c.name AS calf_name
            FROM feeding_records f JOIN calves c ON f.calf_id = c.id
            WHERE f.id = ?
            """,
            (feeding_id,),
        ).fetchone()
    return dict(row)


@app.delete("/api/feedings/{feeding_id}")
def delete_feeding(feeding_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM feeding_records WHERE id = ? AND user_id = ?", (feeding_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Feeding record not found.")
        conn.execute("DELETE FROM feeding_records WHERE id = ? AND user_id = ?", (feeding_id, uid))
    return {"deleted": True, "id": feeding_id}


# ==========================================================
# AUTOMATIC REMINDERS
# ==========================================================


@app.get("/api/reminders")
def list_reminders(
    calf_id: str | None = Query(default=None),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    uid = current_user["sub"]
    query = """
        SELECT r.*, COALESCE(c.name, '') AS calf_name
        FROM reminders r
        LEFT JOIN calves c ON r.calf_id = c.id
        WHERE r.user_id = ?
    """
    params: list[Any] = [uid]
    if calf_id:
        query += " AND r.calf_id = ?"
        params.append(calf_id)
    query += " ORDER BY r.is_completed ASC, r.due_date ASC, r.due_time ASC"
    with db_session() as conn:
        rows = conn.execute(query, tuple(params)).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/reminders", status_code=status.HTTP_201_CREATED)
def create_reminder(payload: ReminderPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    try:
        due = parse_iso_date(payload.due_date, "due_date").isoformat()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    rem_id = str(uuid.uuid4())
    with db_session() as conn:
        if payload.calf_id:
            calf = conn.execute("SELECT id FROM calves WHERE id = ? AND user_id = ?", (payload.calf_id, uid)).fetchone()
            if not calf:
                raise HTTPException(status_code=404, detail="Calf not found.")
        conn.execute(
            """
            INSERT INTO reminders (id, user_id, calf_id, category, title, due_date, due_time, notes, is_completed, completed_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, '', ?)
            """,
            (
                rem_id,
                uid,
                payload.calf_id.strip(),
                payload.category,
                payload.title.strip(),
                due,
                payload.due_time.strip(),
                payload.notes.strip(),
                now_iso(),
            ),
        )
        row = conn.execute(
            """
            SELECT r.*, COALESCE(c.name, '') AS calf_name
            FROM reminders r LEFT JOIN calves c ON r.calf_id = c.id
            WHERE r.id = ?
            """,
            (rem_id,),
        ).fetchone()
    return dict(row)


@app.patch("/api/reminders/{reminder_id}/toggle")
def toggle_reminder(reminder_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT * FROM reminders WHERE id = ? AND user_id = ?", (reminder_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Reminder not found.")
        new_completed = 0 if existing["is_completed"] == 1 else 1
        completed_at = now_iso() if new_completed == 1 else ""
        conn.execute(
            "UPDATE reminders SET is_completed = ?, completed_at = ? WHERE id = ? AND user_id = ?",
            (new_completed, completed_at, reminder_id, uid),
        )
        row = conn.execute(
            """
            SELECT r.*, COALESCE(c.name, '') AS calf_name
            FROM reminders r LEFT JOIN calves c ON r.calf_id = c.id
            WHERE r.id = ?
            """,
            (reminder_id,),
        ).fetchone()
    return dict(row)


@app.delete("/api/reminders/{reminder_id}")
def delete_reminder(reminder_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute("SELECT id FROM reminders WHERE id = ? AND user_id = ?", (reminder_id, uid)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Reminder not found.")
        conn.execute("DELETE FROM reminders WHERE id = ? AND user_id = ?", (reminder_id, uid))
    return {"deleted": True, "id": reminder_id}


# ==========================================================
# HEALTH RECORDS
# ==========================================================


@app.get("/api/health-records")
def list_health_records(
    calf_id: str | None = Query(default=None),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    uid = current_user["sub"]
    query = """
        SELECT h.*, c.name AS calf_name
        FROM health_records h
        JOIN calves c ON h.calf_id = c.id
        WHERE h.user_id = ?
    """
    params: list[Any] = [uid]
    if calf_id:
        query += " AND h.calf_id = ?"
        params.append(calf_id)
    query += " ORDER BY h.record_date DESC, h.created_at DESC"
    with db_session() as conn:
        rows = conn.execute(query, tuple(params)).fetchall()
    return {
        "disclaimer": HEALTH_RECORD_DISCLAIMER,
        "records": [dict(r) for r in rows],
    }


@app.post("/api/health-records", status_code=status.HTTP_201_CREATED)
def create_health_record(payload: HealthRecordPayload, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    try:
        r_date = parse_iso_date(payload.record_date, "record_date").isoformat()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    rec_id = str(uuid.uuid4())
    with db_session() as conn:
        calf = conn.execute("SELECT id FROM calves WHERE id = ? AND user_id = ?", (payload.calf_id, uid)).fetchone()
        if not calf:
            raise HTTPException(status_code=404, detail="Calf not found.")
        conn.execute(
            """
            INSERT INTO health_records (id, user_id, calf_id, record_date, record_type, title, symptoms, medication, dosage, vet_name, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rec_id,
                uid,
                payload.calf_id,
                r_date,
                payload.record_type,
                payload.title.strip(),
                payload.symptoms.strip(),
                payload.medication.strip(),
                payload.dosage.strip(),
                payload.vet_name.strip(),
                payload.notes.strip(),
                now_iso(),
            ),
        )
        row = conn.execute(
            """
            SELECT h.*, c.name AS calf_name
            FROM health_records h JOIN calves c ON h.calf_id = c.id
            WHERE h.id = ?
            """,
            (rec_id,),
        ).fetchone()
    return dict(row)


@app.delete("/api/health-records/{record_id}")
def delete_health_record(record_id: str, current_user: dict[str, Any] = Depends(get_current_user)):
    uid = current_user["sub"]
    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM health_records WHERE id = ? AND user_id = ?", (record_id, uid)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Health record not found.")
        conn.execute("DELETE FROM health_records WHERE id = ? AND user_id = ?", (record_id, uid))
    return {"deleted": True, "id": record_id}


# ==========================================================
# STATIC FRONTEND & SPA FALLBACK
# ==========================================================

SPA_ROUTES = {
    "/",
    "/my-cows",
    "/calves",
    "/milk-calculator",
    "/feeding",
    "/reminders",
    "/health-records",
    "/history",
    "/vet-help",
    "/settings",
    "/result",
    "/auth",
}


@app.get("/")
def root_or_spa(request: Request):
    accept = request.headers.get("accept", "")
    if "text/html" in accept and (FRONTEND_DIR / "index.html").exists():
        return FileResponse(FRONTEND_DIR / "index.html")
    return {
        "message": "CowCare AI API is running",
        "model_loaded": True,
        "classes": classes,
    }


@app.get("/{full_path:path}")
def serve_frontend(full_path: str):
    if full_path.startswith("api/") or full_path in {"health", "predict"}:
        raise HTTPException(status_code=404, detail="Endpoint not found.")
    if FRONTEND_DIR.exists():
        candidate = (FRONTEND_DIR / full_path).resolve()
        if candidate.is_file() and str(candidate).startswith(str(FRONTEND_DIR.resolve())):
            return FileResponse(candidate)
        if f"/{full_path}" in SPA_ROUTES or "." not in Path(full_path).name:
            index_file = FRONTEND_DIR / "index.html"
            if index_file.exists():
                return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Not found.")
