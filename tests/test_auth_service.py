# tests/test_auth_service.py
import pytest
from app_tracker.services.auth_service import (
    AuthService, ValidationError, UserAlreadyExistsError, InvalidCredentialsError
)


def test_register_success(temp_db):
    auth = AuthService()
    user = auth.register("samar", "samar@example.com", "strongpass1")
    assert user.id is not None
    assert user.username == "samar"


def test_register_short_username_fails(temp_db):
    auth = AuthService()
    with pytest.raises(ValidationError):
        auth.register("ab", "a@b.com", "strongpass1")


def test_register_short_password_fails(temp_db):
    auth = AuthService()
    with pytest.raises(ValidationError):
        auth.register("validname", "a@b.com", "short")


def test_register_invalid_email_fails(temp_db):
    auth = AuthService()
    with pytest.raises(ValidationError):
        auth.register("validname", "not-an-email", "strongpass1")


def test_duplicate_username_fails(temp_db):
    auth = AuthService()
    auth.register("samar", "a@b.com", "strongpass1")
    with pytest.raises(UserAlreadyExistsError):
        auth.register("samar", "other@b.com", "strongpass1")


def test_login_success(temp_db):
    auth = AuthService()
    auth.register("samar", "samar@example.com", "strongpass1")
    user = auth.login("samar", "strongpass1")
    assert user.username == "samar"


def test_login_wrong_password_fails(temp_db):
    auth = AuthService()
    auth.register("samar", "samar@example.com", "strongpass1")
    with pytest.raises(InvalidCredentialsError):
        auth.login("samar", "wrongpass")


def test_login_unknown_user_fails(temp_db):
    auth = AuthService()
    with pytest.raises(InvalidCredentialsError):
        auth.login("ghost", "whatever12")
