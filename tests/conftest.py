# tests/conftest.py
"""Shared pytest fixtures: a fresh temporary database + a seeded user."""
import pytest
from app_tracker.data import database
from app_tracker.services.auth_service import AuthService


@pytest.fixture
def temp_db(tmp_path):
    """Create an isolated SQLite DB for one test, then clean up."""
    db_file = tmp_path / "test_tracker.db"
    database.set_db_path(db_file)
    database.init_db()
    yield db_file
    database.set_db_path(None)


@pytest.fixture
def test_user(temp_db):
    """Create a real user in the temp DB and return it.
    Applications must reference an existing user (foreign key)."""
    auth = AuthService()
    return auth.register("tester", "tester@example.com", "password123")
