# tests/test_job_service.py
import pytest
from app_tracker.services.job_service import JobService, JobServiceError
from app_tracker.domain.job_application import JobApplication


def _make(user_id=1, **kw) -> JobApplication:
    defaults = dict(user_id=user_id, company_name="Acme", job_title="Dev", status="Saved")
    defaults.update(kw)
    return JobApplication(**defaults)


def test_create_and_list(test_user):
    svc = JobService()
    svc.create(_make(user_id=test_user.id, company_name="Google"))
    rows = svc.list_for_user(test_user.id)
    assert len(rows) == 1
    assert rows[0].company_name == "Google"


def test_company_required(temp_db):
    svc = JobService()
    with pytest.raises(JobServiceError):
        svc.create(_make(company_name=""))


def test_title_required(temp_db):
    svc = JobService()
    with pytest.raises(JobServiceError):
        svc.create(_make(job_title=""))


def test_invalid_status_rejected(temp_db):
    svc = JobService()
    with pytest.raises(JobServiceError):
        svc.create(_make(status="NotAStatus"))


def test_search_by_status(test_user):
    svc = JobService()
    svc.create(_make(user_id=test_user.id, company_name="A", status="Applied"))
    svc.create(_make(user_id=test_user.id, company_name="B", status="Interview"))
    found = svc.search(test_user.id, status="Interview")
    assert len(found) == 1
    assert found[0].status == "Interview"
