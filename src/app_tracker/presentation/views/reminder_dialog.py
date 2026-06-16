# src/app_tracker/presentation/views/reminder_dialog.py
"""Popup shown after login listing upcoming deadlines/follow-ups."""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QHBoxLayout
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt


class ReminderDialog(QDialog):
    def __init__(self, parent, reminders: list):
        super().__init__(parent)
        self.setWindowTitle("Upcoming Reminders")
        self.resize(460, 360)

        layout = QVBoxLayout()
        header = QLabel(f"⏰ You have {len(reminders)} item(s) due soon")
        header.setStyleSheet("font-size: 15px; font-weight: bold;")
        layout.addWidget(header)

        listw = QListWidget()
        for r in reminders:
            if r.days_left <= 0:
                when = "DUE TODAY" if r.days_left == 0 else "OVERDUE"
            else:
                when = f"in {r.days_left} day(s)"
            item = QListWidgetItem(
                f"[{r.kind}] {r.title}\n    due {r.due_date} — {when}")
            # Color urgency: red if <=2 days, orange otherwise
            if r.days_left <= 2:
                item.setForeground(QColor("#c0392b"))
            else:
                item.setForeground(QColor("#e67e22"))
            listw.addItem(item)
        layout.addWidget(listw)

        buttons = QHBoxLayout()
        buttons.addStretch()
        ok = QPushButton("Got it")
        ok.clicked.connect(self.accept)
        buttons.addWidget(ok)
        layout.addLayout(buttons)

        self.setLayout(layout)
