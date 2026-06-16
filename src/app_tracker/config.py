# src/app_tracker/config.py
"""
Central configuration: all file paths live here, nothing is hard-coded
elsewhere. If you ever change where data is stored, you change ONE file.
"""
from pathlib import Path
import os

APP_NAME = "ApplicationTracker"


def _data_dir() -> Path:
    """
    Returns the folder where we store the database and user documents.

    We use the OS user-data folder (LOCALAPPDATA on Windows), NOT the
    project folder. Why? So personal data stays out of Git, survives
    reinstalls, and follows OS conventions.
    """
    base = os.getenv("LOCALAPPDATA") or str(Path.home())
    directory = Path(base) / APP_NAME
    directory.mkdir(parents=True, exist_ok=True)  # create if missing
    return directory


DATA_DIR = _data_dir()
DB_PATH = DATA_DIR / "tracker.db"
DOCS_DIR = DATA_DIR / "documents"
DOCS_DIR.mkdir(exist_ok=True)
