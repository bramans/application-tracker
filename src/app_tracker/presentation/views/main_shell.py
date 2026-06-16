# src/app_tracker/presentation/views/main_shell.py
"""
The main application shell shown after login:
a left navigation sidebar + a content area that swaps between modules.
"""
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QStackedWidget, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from app_tracker.services.session import Session
from app_tracker.presentation.viewmodels.master_viewmodel import MasterViewModel
from app_tracker.presentation.viewmodels.job_viewmodel import JobViewModel
from app_tracker.presentation.views.master_list_view import MasterListView
from app_tracker.presentation.views.job_list_view import JobListView


class MainShell(QWidget):
    logout_requested = pyqtSignal()

    def __init__(self, session: Session):
        super().__init__()
        self.session = session
        self._build_ui()

    def _build_ui(self) -> None:
        root = QHBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- Sidebar ---
        sidebar = QVBoxLayout()
        sidebar.setContentsMargins(10, 20, 10, 20)
        sidebar.setSpacing(8)

        user = self.session.current_user
        hello = QLabel(f"👤 {user.username}")
        hello.setStyleSheet("font-weight: bold; font-size: 14px;")
        hello.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_masters = QPushButton("🎓  Master's")
        self.btn_jobs = QPushButton("💼  Jobs")
        self.btn_dashboard = QPushButton("📊  Dashboard")
        self.btn_logout = QPushButton("🚪  Logout")
        self.btn_backup = QPushButton("💾  Backup")
        self.btn_reminders = QPushButton("⏰  Reminders")
        self.btn_restore = QPushButton("♻️  Restore")


        for b in (self.btn_masters, self.btn_jobs, self.btn_dashboard):
            b.setCheckable(True)               # acts like a tab
            b.setMinimumHeight(40)

        sidebar.addWidget(hello)
        sidebar.addSpacing(20)
        sidebar.addWidget(self.btn_masters)
        sidebar.addWidget(self.btn_jobs)
        sidebar.addWidget(self.btn_dashboard)
        sidebar.addWidget(self.btn_backup)
        sidebar.addWidget(self.btn_reminders)
        sidebar.addWidget(self.btn_restore)

        sidebar.addStretch()                   # push logout to the bottom
        sidebar.addWidget(self.btn_logout)

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setFixedWidth(180)
        sidebar_widget.setStyleSheet("background: #2c3e50; color: white;")

        # --- Content area (swappable screens) ---
        self.content = QStackedWidget()

        master_vm = MasterViewModel(self.session)
        job_vm = JobViewModel(self.session)
        self.masters_view = MasterListView(master_vm)
        self.jobs_view = JobListView(job_vm)
        from app_tracker.presentation.views.dashboard_view import DashboardView
        self.dashboard_view = DashboardView(self.session)

        self.content.addWidget(self.masters_view)        # index 0
        self.content.addWidget(self.jobs_view)           # index 1
        self.content.addWidget(self.dashboard_view)  # index 2

        root.addWidget(sidebar_widget)
        root.addWidget(self.content, stretch=1)
        self.setLayout(root)

        # --- Wire navigation ---
        self.btn_masters.clicked.connect(lambda: self._select(0, self.btn_masters))
        self.btn_jobs.clicked.connect(lambda: self._select(1, self.btn_jobs))
        self.btn_dashboard.clicked.connect(lambda: self._select(2, self.btn_dashboard))
        self.btn_backup.clicked.connect(self._on_backup)
        self.btn_reminders.clicked.connect(self._on_reminders)
        self.btn_restore.clicked.connect(self._on_restore)

        self.btn_logout.clicked.connect(self.logout_requested.emit)

        self._select(0, self.btn_masters)   # start on Master's

    def _select(self, index: int, clicked_btn: QPushButton) -> None:
        self.content.setCurrentIndex(index)
        for b in (self.btn_masters, self.btn_jobs, self.btn_dashboard):
            b.setChecked(b is clicked_btn)
        if index == 2:                       # dashboard tab
            self.dashboard_view.refresh()    # always show fresh numbers

    def _on_backup(self) -> None:
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        from app_tracker.services.backup_service import BackupService, BackupServiceError
        svc = BackupService()
        path, _ = QFileDialog.getSaveFileName(
            self, "Save backup", svc.suggested_filename(),
            "Database (*.db)")
        if not path:
            return
        try:
            svc.backup(path)
            QMessageBox.information(self, "Backup", f"Backup saved to:\n{path}")
        except BackupServiceError as e:
            QMessageBox.warning(self, "Backup failed", str(e))

    def _on_restore(self) -> None:
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        from app_tracker.services.backup_service import BackupService, BackupServiceError
        confirm = QMessageBox.warning(
            self, "Restore",
            "Restoring will REPLACE your current data with the backup.\n"
            "A safety copy of current data will be kept.\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm != QMessageBox.StandardButton.Yes:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose backup", "", "Database (*.db)")
        if not path:
            return
        try:
            BackupService().restore(path)
            QMessageBox.information(
                self, "Restore",
                "Restore complete. Please restart the app to see the data.")
        except BackupServiceError as e:
            QMessageBox.warning(self, "Restore failed", str(e))
        
    def _on_reminders(self) -> None:
        from PyQt6.QtWidgets import QMessageBox
        from app_tracker.services.reminder_service import ReminderService
        from app_tracker.presentation.views.reminder_dialog import ReminderDialog
        reminders = ReminderService().upcoming(self.session.current_user.id, days_ahead=7)
        if reminders:
            ReminderDialog(self, reminders).exec()
        else:
            QMessageBox.information(self, "Reminders", "Nothing due in the next 7 days. 🎉")


