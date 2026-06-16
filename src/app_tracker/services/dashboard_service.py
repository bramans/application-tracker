# src/app_tracker/services/dashboard_service.py
"""Aggregates statistics for the dashboard from both modules."""
from dataclasses import dataclass, field
from app_tracker.data.repositories.master_repository import MasterRepository
from app_tracker.data.repositories.job_repository import JobRepository
from app_tracker.services.master_service import VALID_STATUSES as MASTER_STATUSES
from app_tracker.services.job_service import VALID_STATUSES as JOB_STATUSES


@dataclass
class DashboardData:
    master_by_status: dict = field(default_factory=dict)
    job_by_status: dict = field(default_factory=dict)
    master_by_month: dict = field(default_factory=dict)
    master_total: int = 0
    job_total: int = 0


class DashboardService:
    def __init__(self, master_repo=None, job_repo=None):
        self.masters = master_repo or MasterRepository()
        self.jobs = job_repo or JobRepository()

    def build(self, user_id: int) -> DashboardData:
        m_status = self.masters.count_by_status(user_id)
        j_status = self.jobs.count_by_status(user_id)

        # Ensure every defined status appears (with 0 if missing) so charts
        # are consistent even when some statuses have no data yet.
        m_full = {s: m_status.get(s, 0) for s in MASTER_STATUSES}
        j_full = {s: j_status.get(s, 0) for s in JOB_STATUSES}

        return DashboardData(
            master_by_status=m_full,
            job_by_status=j_full,
            master_by_month=self.masters.count_by_month(user_id),
            master_total=sum(m_full.values()),
            job_total=sum(j_full.values()),
        )
