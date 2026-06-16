# tests/test_dashboard_service.py
from app_tracker.services.dashboard_service import DashboardService
from app_tracker.services.master_service import MasterService
from app_tracker.services.job_service import JobService
from app_tracker.domain.master_application import MasterApplication
from app_tracker.domain.job_application import JobApplication


def test_dashboard_counts(test_user):
    uid = test_user.id
    ms = MasterService()
    ms.create(MasterApplication(user_id=uid, master_name="A", status="Accepted"))
    ms.create(MasterApplication(user_id=uid, master_name="B", status="Accepted"))
    ms.create(MasterApplication(user_id=uid, master_name="C", status="Rejected"))

    js = JobService()
    js.create(JobApplication(user_id=uid, company_name="X", job_title="Dev", status="Offer"))

    data = DashboardService().build(uid)
    assert data.master_total == 3
    assert data.master_by_status["Accepted"] == 2
    assert data.master_by_status["Rejected"] == 1
    assert data.master_by_status["Draft"] == 0
    assert data.job_total == 1
    assert data.job_by_status["Offer"] == 1
