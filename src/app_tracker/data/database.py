# src/app_tracker/data/database.py
"""
Owns the SQLite connection and creates the database schema.
This is the ONLY place that opens a raw connection.
"""
import sqlite3
from app_tracker.config import DB_PATH

# A module-level override used by tests. None = use the real DB_PATH.
_db_path_override = None



def set_db_path(path) -> None:
    """Point the app at a different database file (used in tests)."""
    global _db_path_override
    _db_path_override = path



def _current_path():
    return _db_path_override or DB_PATH




def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_current_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# The full schema. "IF NOT EXISTS" makes init_db() safe to run on every launch.
SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS master_applications (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL,
    master_name         TEXT NOT NULL,
    faculty_name        TEXT,
    university_name     TEXT,
    application_type    TEXT CHECK(application_type IN ('Research','Professional')),
    submission_date     TEXT,
    deadline            TEXT,
    status              TEXT CHECK(status IN
                          ('Draft','Submitted','In Process','Accepted','Waiting List','Rejected'))
                          DEFAULT 'Draft',
    portal_url          TEXT,
    portal_username     TEXT,
    portal_password_enc TEXT,
    notes               TEXT,
    comments            TEXT,
    created_at          TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS job_applications (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL,
    company_name     TEXT NOT NULL,
    job_title        TEXT NOT NULL,
    location         TEXT,
    job_link         TEXT,
    application_date TEXT,
    follow_up_date   TEXT,
    status           TEXT CHECK(status IN
                        ('Saved','Applied','Interview','Offer','Rejected'))
                        DEFAULT 'Saved',
    notes            TEXT,
    created_at       TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS documents (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_type  TEXT NOT NULL CHECK(owner_type IN ('master','job')),
    owner_id    INTEGER NOT NULL,
    doc_type    TEXT NOT NULL,
    file_path   TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_master_user       ON master_applications(user_id);
CREATE INDEX IF NOT EXISTS idx_master_university ON master_applications(university_name);
CREATE INDEX IF NOT EXISTS idx_master_status     ON master_applications(status);
CREATE INDEX IF NOT EXISTS idx_job_user          ON job_applications(user_id);
CREATE INDEX IF NOT EXISTS idx_job_status        ON job_applications(status);
CREATE INDEX IF NOT EXISTS idx_doc_owner         ON documents(owner_type, owner_id);
"""

def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)
