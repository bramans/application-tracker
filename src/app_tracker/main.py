# src/app_tracker/main.py
"""Application entry point."""
import sys
from PyQt6.QtWidgets import QApplication
from app_tracker.data.database import init_db
from app_tracker.presentation.views.app_window import AppWindow


def main() -> None:
    init_db()
    app = QApplication(sys.argv)
    window = AppWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
