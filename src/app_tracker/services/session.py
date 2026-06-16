# src/app_tracker/services/session.py
"""Tracks the currently logged-in user for the running app."""
from typing import Optional
from app_tracker.domain.user import User


class Session:
    def __init__(self) -> None:
        self.current_user: Optional[User] = None

    def login(self, user: User) -> None:
        self.current_user = user

    def logout(self) -> None:
        self.current_user = None

    @property
    def is_authenticated(self) -> bool:
        return self.current_user is not None
