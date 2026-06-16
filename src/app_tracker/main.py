# src/app_tracker/main.py
"""Application entry point."""
import sys
from PyQt6.QtWidgets import QApplication, QLabel
from app_tracker.data.database import init_db


def main() -> None:
    init_db()  # make sure the database/tables exist before the UI starts

    app = QApplication(sys.argv)
    label = QLabel("Application Tracker — Phase 1 complete ✅")
    label.resize(360, 120)
    label.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
