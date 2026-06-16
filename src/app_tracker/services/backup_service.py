# src/app_tracker/services/backup_service.py
"""Backup and restore the entire SQLite database (a single file)."""
import shutil
from datetime import datetime
from pathlib import Path
from app_tracker.config import DB_PATH


class BackupServiceError(Exception):
    pass


class BackupService:

    def backup(self, dest_path: str) -> str:
        """Copy the live database to a chosen location."""
        if not Path(DB_PATH).exists():
            raise BackupServiceError("No database found to back up.")
        try:
            shutil.copy2(DB_PATH, dest_path)
        except OSError as e:
            raise BackupServiceError(f"Backup failed: {e}")
        return dest_path

    def restore(self, source_path: str) -> None:
        """Replace the live database with a backup file."""
        src = Path(source_path)
        if not src.exists():
            raise BackupServiceError("Backup file does not exist.")
        try:
            # Safety: keep a copy of the current DB before overwriting
            if Path(DB_PATH).exists():
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safety = Path(DB_PATH).with_name(f"pre_restore_{stamp}.db")
                shutil.copy2(DB_PATH, safety)
            shutil.copy2(src, DB_PATH)
        except OSError as e:
            raise BackupServiceError(f"Restore failed: {e}")

    def suggested_filename(self) -> str:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"tracker_backup_{stamp}.db"
