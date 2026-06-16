# src/app_tracker/presentation/views/master_form_view.py
"""Dialog form to add or edit a Master's application."""
from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QComboBox, QTextEdit,
    QDialogButtonBox, QDateEdit, QVBoxLayout
)
from PyQt6.QtCore import QDate
from app_tracker.domain.master_application import MasterApplication
from app_tracker.services.master_service import (
    VALID_STATUSES, VALID_TYPES, MasterService
)


class MasterFormDialog(QDialog):
    def __init__(self, parent=None, existing: MasterApplication | None = None,
                 service: MasterService | None = None):
        super().__init__(parent)
        self.existing = existing
        self.service = service or MasterService()
        self.setWindowTitle("Edit Application" if existing else "Add Application")
        self.resize(420, 560)
        self._build_ui()
        if existing:
            self._populate(existing)

    def _build_ui(self) -> None:
        form = QFormLayout()

        self.master_name = QLineEdit()
        self.faculty = QLineEdit()
        self.university = QLineEdit()

        self.app_type = QComboBox()
        self.app_type.addItem("")               # allow blank
        self.app_type.addItems(VALID_TYPES)

        self.submission = QDateEdit(calendarPopup=True)
        self.submission.setDisplayFormat("yyyy-MM-dd")
        self.submission.setDate(QDate.currentDate())

        self.deadline = QDateEdit(calendarPopup=True)
        self.deadline.setDisplayFormat("yyyy-MM-dd")
        self.deadline.setDate(QDate.currentDate())

        self.status = QComboBox()
        self.status.addItems(VALID_STATUSES)

        self.portal_url = QLineEdit()
        self.portal_username = QLineEdit()
        self.portal_password = QLineEdit()
        self.portal_password.setEchoMode(QLineEdit.EchoMode.Password)

        self.notes = QTextEdit()
        self.comments = QTextEdit()

        form.addRow("Master Name *", self.master_name)
        form.addRow("Faculty", self.faculty)
        form.addRow("University", self.university)
        form.addRow("Type", self.app_type)
        form.addRow("Submission Date", self.submission)
        form.addRow("Deadline", self.deadline)
        form.addRow("Status", self.status)
        form.addRow("Portal URL", self.portal_url)
        form.addRow("Portal Username", self.portal_username)
        form.addRow("Portal Password", self.portal_password)
        form.addRow("Notes", self.notes)
        form.addRow("Comments", self.comments)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def _populate(self, app: MasterApplication) -> None:
        self.master_name.setText(app.master_name or "")
        self.faculty.setText(app.faculty_name or "")
        self.university.setText(app.university_name or "")
        if app.application_type:
            self.app_type.setCurrentText(app.application_type)
        if app.submission_date:
            self.submission.setDate(QDate.fromString(app.submission_date, "yyyy-MM-dd"))
        if app.deadline:
            self.deadline.setDate(QDate.fromString(app.deadline, "yyyy-MM-dd"))
        self.status.setCurrentText(app.status)
        self.portal_url.setText(app.portal_url or "")
        self.portal_username.setText(app.portal_username or "")
        # Reveal the decrypted portal password when editing
        self.portal_password.setText(self.service.reveal_portal_password(app))
        self.notes.setPlainText(app.notes or "")
        self.comments.setPlainText(app.comments or "")

    def get_data(self) -> tuple[MasterApplication, str]:
        """Returns (entity, plain_portal_password). entity.user_id set later."""
        app = MasterApplication(
            user_id=0,  # filled by the ViewModel
            master_name=self.master_name.text().strip(),
            faculty_name=self.faculty.text().strip() or None,
            university_name=self.university.text().strip() or None,
            application_type=self.app_type.currentText() or None,
            submission_date=self.submission.date().toString("yyyy-MM-dd"),
            deadline=self.deadline.date().toString("yyyy-MM-dd"),
            status=self.status.currentText(),
            portal_url=self.portal_url.text().strip() or None,
            portal_username=self.portal_username.text().strip() or None,
            notes=self.notes.toPlainText().strip() or None,
            comments=self.comments.toPlainText().strip() or None,
        )
        if self.existing:
            app.id = self.existing.id
        return app, self.portal_password.text()
