# src/app_tracker/presentation/viewmodels/master_viewmodel.py
"""ViewModel for the Master's applications screen."""
from PyQt6.QtCore import QObject, pyqtSignal
from app_tracker.services.master_service import MasterService, MasterServiceError
from app_tracker.services.session import Session
from app_tracker.domain.master_application import MasterApplication


class MasterViewModel(QObject):
    data_changed = pyqtSignal(list)     # carries list[MasterApplication]
    operation_failed = pyqtSignal(str)
    operation_succeeded = pyqtSignal(str)

    def __init__(self, session: Session, service: MasterService | None = None):
        super().__init__()
        self.session = session
        self.service = service or MasterService()

    @property
    def _user_id(self) -> int:
        return self.session.current_user.id   # logged-in user

    def load(self) -> None:
        self.data_changed.emit(self.service.list_for_user(self._user_id))

    def search(self, university="", faculty="", master_name="", status="") -> None:
        results = self.service.search(
            self._user_id,
            university=university or None,
            faculty=faculty or None,
            master_name=master_name or None,
            status=status or None,
        )
        self.data_changed.emit(results)

    def save(self, app: MasterApplication, portal_password_plain: str,
             is_new: bool) -> None:
        try:
            app.user_id = self._user_id
            if is_new:
                self.service.create(app, portal_password_plain)
            else:
                self.service.update(app, portal_password_plain)
            self.operation_succeeded.emit("Saved successfully.")
            self.load()
        except MasterServiceError as e:
            self.operation_failed.emit(str(e))

    def delete(self, app_id: int) -> None:
        self.service.delete(app_id)
        self.operation_succeeded.emit("Deleted.")
        self.load()


    def export_rows(self) -> tuple[list[str], list[dict]]:
        headers = ["Master", "Faculty", "University", "Type",
                   "Submission", "Deadline", "Status"]
        rows = []
        for a in self.service.list_for_user(self._user_id):
            rows.append({
                "Master": a.master_name or "",
                "Faculty": a.faculty_name or "",
                "University": a.university_name or "",
                "Type": a.application_type or "",
                "Submission": a.submission_date or "",
                "Deadline": a.deadline or "",
                "Status": a.status or "",
            })
        return headers, rows
