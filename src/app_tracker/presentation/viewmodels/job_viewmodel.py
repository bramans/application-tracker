# src/app_tracker/presentation/viewmodels/job_viewmodel.py
"""ViewModel for the Jobs screen."""
from PyQt6.QtCore import QObject, pyqtSignal
from app_tracker.services.job_service import JobService, JobServiceError
from app_tracker.services.session import Session
from app_tracker.domain.job_application import JobApplication


class JobViewModel(QObject):
    data_changed = pyqtSignal(list)
    operation_failed = pyqtSignal(str)
    operation_succeeded = pyqtSignal(str)

    def __init__(self, session: Session, service: JobService | None = None):
        super().__init__()
        self.session = session
        self.service = service or JobService()

    @property
    def _user_id(self) -> int:
        return self.session.current_user.id

    def load(self) -> None:
        self.data_changed.emit(self.service.list_for_user(self._user_id))

    def search(self, company="", job_title="", status="") -> None:
        self.data_changed.emit(self.service.search(
            self._user_id,
            company=company or None,
            job_title=job_title or None,
            status=status or None,
        ))

    def save(self, job: JobApplication, is_new: bool) -> None:
        try:
            job.user_id = self._user_id
            if is_new:
                self.service.create(job)
            else:
                self.service.update(job)
            self.operation_succeeded.emit("Saved successfully.")
            self.load()
        except JobServiceError as e:
            self.operation_failed.emit(str(e))

    def delete(self, job_id: int) -> None:
        self.service.delete(job_id)
        self.operation_succeeded.emit("Deleted.")
        self.load()

    def export_rows(self) -> tuple[list[str], list[dict]]:
        headers = ["Company", "Job Title", "Location", "Status",
                   "Applied", "Follow-up", "Job Link"]
        rows = []
        for j in self.service.list_for_user(self._user_id):
            rows.append({
                "Company": j.company_name or "",
                "Job Title": j.job_title or "",
                "Location": j.location or "",
                "Status": j.status or "",
                "Applied": j.application_date or "",
                "Follow-up": j.follow_up_date or "",
                "Job Link": j.job_link or "",
            })
        return headers, rows

