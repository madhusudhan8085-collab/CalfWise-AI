"""SQLite database connection and idempotent migration manager for CowCare AI."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "cowcare.db"


def get_db_path() -> Path:
    """Return the configured SQLite database path."""
    env_path = os.getenv("COWCARE_DB_PATH", "").strip()
    return Path(env_path) if env_path else DEFAULT_DB_PATH


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    """Open a SQLite connection with row factory and foreign keys enabled."""
    target = db_path or get_db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def db_session(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Context manager yielding a committed or rolled-back SQLite connection."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


MIGRATIONS: list[tuple[str, str]] = [
    (
        "001_initial_schema",
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT DEFAULT '',
            farm_name TEXT DEFAULT '',
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS cows (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            name TEXT NOT NULL,
            breed TEXT DEFAULT '',
            age TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            latest_status TEXT DEFAULT '',
            latest_condition TEXT DEFAULT '',
            latest_confidence REAL,
            latest_message TEXT DEFAULT '',
            last_checked TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS screenings (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            cow_id TEXT DEFAULT '',
            calf_id TEXT DEFAULT '',
            animal_name TEXT NOT NULL,
            condition TEXT NOT NULL,
            confidence REAL,
            status TEXT NOT NULL,
            message TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS calves (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            name TEXT NOT NULL,
            tag_id TEXT DEFAULT '',
            dob TEXT NOT NULL,
            gender TEXT NOT NULL CHECK (gender IN ('Female', 'Male')),
            breed TEXT DEFAULT '',
            birth_weight_kg REAL NOT NULL CHECK (birth_weight_kg > 0),
            mother_name TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS weight_records (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            calf_id TEXT NOT NULL,
            recorded_date TEXT NOT NULL,
            weight_kg REAL NOT NULL CHECK (weight_kg > 0),
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (calf_id) REFERENCES calves(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS feeding_records (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            calf_id TEXT NOT NULL,
            feeding_date TEXT NOT NULL,
            session TEXT NOT NULL CHECK (session IN ('Morning', 'Afternoon', 'Evening')),
            planned_liters REAL NOT NULL CHECK (planned_liters >= 0),
            actual_liters REAL CHECK (actual_liters IS NULL OR actual_liters >= 0),
            feed_type TEXT NOT NULL DEFAULT 'whole_milk',
            status TEXT NOT NULL DEFAULT 'Planned' CHECK (status IN ('Planned', 'Completed', 'Skipped')),
            notes TEXT DEFAULT '',
            completed_at TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (calf_id) REFERENCES calves(id) ON DELETE CASCADE,
            UNIQUE (user_id, calf_id, feeding_date, session)
        );

        CREATE TABLE IF NOT EXISTS reminders (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            calf_id TEXT DEFAULT '',
            category TEXT NOT NULL CHECK (category IN ('Feeding', 'Weight', 'Vaccination', 'Deworming', 'Health Checkup')),
            title TEXT NOT NULL,
            due_date TEXT NOT NULL,
            due_time TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            is_completed INTEGER NOT NULL DEFAULT 0 CHECK (is_completed IN (0, 1)),
            completed_at TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS health_records (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            calf_id TEXT NOT NULL,
            record_date TEXT NOT NULL,
            record_type TEXT NOT NULL CHECK (record_type IN ('Observation', 'Symptom', 'Vaccination', 'Medication', 'Vet Visit')),
            title TEXT NOT NULL,
            symptoms TEXT DEFAULT '',
            medication TEXT DEFAULT '',
            dosage TEXT DEFAULT '',
            vet_name TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (calf_id) REFERENCES calves(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_cows_user ON cows(user_id);
        CREATE INDEX IF NOT EXISTS idx_calves_user ON calves(user_id);
        CREATE INDEX IF NOT EXISTS idx_weights_calf_date ON weight_records(calf_id, recorded_date);
        CREATE INDEX IF NOT EXISTS idx_feedings_user_date ON feeding_records(user_id, feeding_date);
        CREATE INDEX IF NOT EXISTS idx_reminders_user_due ON reminders(user_id, due_date, is_completed);
        CREATE INDEX IF NOT EXISTS idx_health_calf_date ON health_records(calf_id, record_date);
        """,
    ),
]


def run_migrations(db_path: Path | None = None) -> None:
    """Apply any pending database migrations without altering existing data."""
    with db_session(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TEXT NOT NULL
            );
            """
        )
        applied = {
            row["version"]
            for row in conn.execute("SELECT version FROM schema_migrations").fetchall()
        }
        for version, sql in MIGRATIONS:
            if version in applied:
                continue
            conn.executescript(sql)
            conn.execute(
                "INSERT INTO schema_migrations (version, applied_at) VALUES (?, datetime('now'))",
                (version,),
            )
