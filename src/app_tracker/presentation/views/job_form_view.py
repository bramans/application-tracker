# src/app_tracker/presentation/views/job_form_view.py
"""Dialog form to add or edit a job application."""
from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QComboBox, QTextEdit,
    QDialogButtonBox, QDateEdit, QVBoxLayout
)
from PyQt6.QtCore import QDate
from app_tracker.domain.job_application import JobApplication
from app_tracker.services.job_service import VALID_STATUSES


class JobFormDialog(QDialog):
    def __init__(self, parent=None, existing: JobApplication | None = None):
        super().__init__(parent)
        self.existing = existing
        self.setWindowTitle("Edit Job" if existing else "Add Job")
        self.resize(420, 480)
        self._build_ui()
        if existing:
            self._populate(existing)

    def _build_ui(self) -> None:
        form = QFormLayout()

        self.company = QLineEdit()
        self.title = QLineEdit()
        self.location = QLineEdit()
        self.job_link = QLineEdit()

        self.app_date = QDateEdit(calendarPopup=True)
        self.app_date.setDisplayFormat("yyyy-MM-dd")
        self.app_date.setDate(QDate.currentDate())

        self.follow_up = QDateEdit(calendarPopup=True)
        self.follow_up.setDisplayFormat("yyyy-MM-dd")
        self.follow_up.setDate(QDate.currentDate())

        self.status = QComboBox()
        self.status.addItems(VALID_STATUSES)

        self.notes = QTextEdit()

        form.addRow("Company *", self.company)
        form.addRow("Job Title *", self.title)
        form.addRow("Location", self.location)
        form.addRow("Job Link", self.job_link)
        form.addRow("Application Date", self.app_date)
        form.addRow("Follow-up Date", self.follow_up)
        form.addRow("Status", self.status)
        form.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def _populate(self, job: JobApplication) -> None:
        self.company.setText(job.company_name or "")
        self.title.setText(job.job_title or "")
        self.location.setText(job.location or "")
        self.job_link.setText(job.job_link or "")
        if job.application_date:
            self.app_date.setDate(QDate.fromString(job.application_date, "yyyy-MM-dd"))
        if job.follow_up_date:
            self.follow_up.setDate(QDate.fromString(job.follow_up_date, "yyyy-MM-dd"))
        self.status.setCurrentText(job.status)
        self.notes.setPlainText(job.notes or "")

    def get_data(self) -> JobApplication:
        job = JobApplication(
            user_id=0,  # filled by ViewModel
            company_name=self.company.text().strip(),
            job_title=self.title.text().strip(),
            location=self.location.text().strip() or None,
            job_link=self.job_link.text().strip() or None,
            application_date=self.app_date.date().toString("yyyy-MM-dd"),
            follow_up_date=self.follow_up.date().toString("yyyy-MM-dd"),
            status=self.status.currentText(),
            notes=self.notes.toPlainText().strip() or None,
        )
        if self.existing:
            job.id = self.existing.id
        return job
