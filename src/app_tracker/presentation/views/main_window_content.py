# src/app_tracker/presentation/views/main_window_content.py
"""Temporary post-login screen. Becomes the dashboard in Phase 6."""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal


class MainContent(QWidget):
    logout_requested = pyqtSignal()

    def __init__(self, username: str):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)

        welcome = QLabel(f"Welcome, {username}! 🎉")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setStyleSheet("font-size: 20px; font-weight: bold;")

        info = QLabel("Your dashboard will appear here in Phase 6.")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logout_btn = QPushButton("Logout")
        logout_btn.clicked.connect(self.logout_requested.emit)

        layout.addWidget(welcome)
        layout.addWidget(info)
        layout.addWidget(logout_btn)
        self.setLayout(layout)
