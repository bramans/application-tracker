# tests/test_master_service.py
import pytest
from app_tracker.services.master_service import MasterService, MasterServiceError
from app_tracker.domain.master_application import MasterApplication


def _make(user_id=1, **kw) -> MasterApplication:
    defaults = dict(user_id=user_id, master_name="CS Master", status="Draft")
    defaults.update(kw)
    return MasterApplication(**defaults)


def test_create_and_list(test_user):
    svc = MasterService()
    svc.create(_make(user_id=test_user.id, university_name="University of Carthage"))
    results = svc.list_for_user(test_user.id)
    assert len(results) == 1
    assert results[0].university_name == "University of Carthage"


def test_create_requires_master_name(temp_db):
    svc = MasterService()
    with pytest.raises(MasterServiceError):
        svc.create(_make(master_name="   "))   # validation fails BEFORE the DB


def test_invalid_status_rejected(temp_db):
    svc = MasterService()
    with pytest.raises(MasterServiceError):
        svc.create(_make(status="Banana"))     # validation fails BEFORE the DB


def test_portal_password_is_encrypted_then_recoverable(test_user):
    svc = MasterService()
    app = svc.create(_make(user_id=test_user.id), portal_password_plain="myPortalPass")
    assert app.portal_password_enc != "myPortalPass"
    assert svc.reveal_portal_password(app) == "myPortalPass"


def test_search_by_university(test_user):
    svc = MasterService()
    svc.create(_make(user_id=test_user.id, university_name="University of Carthage"))
    svc.create(_make(user_id=test_user.id, university_name="University of Tunis"))
    found = svc.search(test_user.id, university="Carthage")
    assert len(found) == 1
    assert "Carthage" in found[0].university_name
