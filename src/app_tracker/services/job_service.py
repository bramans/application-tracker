# src/app_tracker/services/job_service.py
"""Business logic for job applications."""
from app_tracker.domain.job_application import JobApplication
from app_tracker.data.repositories.job_repository import JobRepository


class JobServiceError(Exception):
    """Validation or business-rule problem."""


VALID_STATUSES = ("Saved", "Applied", "Interview", "Offer", "Rejected")


class JobService:
    def __init__(self, repo: JobRepository | None = None):
        self.repo = repo or JobRepository()

    def create(self, job: JobApplication) -> JobApplication:
        self._validate(job)
        return self.repo.create(job)

    def update(self, job: JobApplication) -> None:
        self._validate(job)
        self.repo.update(job)

    def delete(self, job_id: int) -> None:
        self.repo.delete(job_id)

    def list_for_user(self, user_id: int) -> list[JobApplication]:
        return self.repo.list_by_user(user_id)

    def search(self, user_id: int, **filters) -> list[JobApplication]:
        return self.repo.search(user_id, **filters)

    @staticmethod
    def _validate(job: JobApplication) -> None:
        if not job.company_name or not job.company_name.strip():
            raise JobServiceError("Company name is required.")
        if not job.job_title or not job.job_title.strip():
            raise JobServiceError("Job title is required.")
        if job.status not in VALID_STATUSES:
            raise JobServiceError("Invalid status.")
