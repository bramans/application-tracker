# src/app_tracker/presentation/views/dashboard_view.py
"""Dashboard: summary stat cards + pie/bar charts for Masters and Jobs."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame, QPushButton
)
from PyQt6.QtCore import Qt
from app_tracker.services.dashboard_service import DashboardService
from app_tracker.services.session import Session
from app_tracker.presentation.views.chart_canvas import ChartCanvas


def _stat_card(title: str, value: int, color: str) -> QFrame:
    card = QFrame()
    card.setStyleSheet(
        f"background:{color}; border-radius:8px; color:white; padding:10px;")
    lay = QVBoxLayout()
    v = QLabel(str(value)); v.setStyleSheet("font-size:26px; font-weight:bold;")
    v.setAlignment(Qt.AlignmentFlag.AlignCenter)
    t = QLabel(title); t.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lay.addWidget(v); lay.addWidget(t)
    card.setLayout(lay)
    return card


class DashboardView(QWidget):
    def __init__(self, session: Session, service: DashboardService | None = None):
        super().__init__()
        self.session = session
        self.service = service or DashboardService()
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.root = QVBoxLayout()

        header = QHBoxLayout()
        header.addWidget(QLabel("Dashboard"))
        header.addStretch()
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refresh)
        header.addWidget(self.refresh_btn)
        self.root.addLayout(header)

        self.cards_row = QHBoxLayout()
        self.root.addLayout(self.cards_row)

        charts = QGridLayout()
        self.master_pie = ChartCanvas()
        self.job_pie = ChartCanvas()
        self.master_bar = ChartCanvas()
        self.trend_bar = ChartCanvas()
        charts.addWidget(self.master_pie, 0, 0)
        charts.addWidget(self.job_pie, 0, 1)
        charts.addWidget(self.master_bar, 1, 0)
        charts.addWidget(self.trend_bar, 1, 1)
        self.root.addLayout(charts)

        self.setLayout(self.root)

    def _clear_cards(self) -> None:
        while self.cards_row.count():
            item = self.cards_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def refresh(self) -> None:
        user = self.session.current_user
        data = self.service.build(user.id)

        # Summary cards
        self._clear_cards()
        self.cards_row.addWidget(_stat_card("Total Master's", data.master_total, "#2980b9"))
        self.cards_row.addWidget(_stat_card("Accepted", data.master_by_status.get("Accepted", 0), "#27ae60"))
        self.cards_row.addWidget(_stat_card("Total Jobs", data.job_total, "#8e44ad"))
        self.cards_row.addWidget(_stat_card("Offers", data.job_by_status.get("Offer", 0), "#e67e22"))

        # Charts
        self.master_pie.draw_pie(data.master_by_status, "Master's by Status")
        self.job_pie.draw_pie(data.job_by_status, "Jobs by Status")
        self.master_bar.draw_bar(data.master_by_status, "Master's Status Counts", "#2980b9")
        self.trend_bar.draw_bar(data.master_by_month, "Master's by Month", "#16a085")
