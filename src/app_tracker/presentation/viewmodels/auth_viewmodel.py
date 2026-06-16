# src/app_tracker/presentation/viewmodels/auth_viewmodel.py
"""
ViewModel for login & registration.
It talks to AuthService and communicates results to the View via signals.
It contains NO PyQt widgets — only QObject + signals — so it stays testable.
"""
from PyQt6.QtCore import QObject, pyqtSignal
from app_tracker.services.auth_service import (
    AuthService, AuthError,
)
from app_tracker.services.session import Session
from app_tracker.domain.user import User


class AuthViewModel(QObject):
    # Signals = "something happened, anyone listening can react"
    login_succeeded = pyqtSignal(object)   # carries the User
    login_failed = pyqtSignal(str)         # carries an error message
    register_succeeded = pyqtSignal(object)
    register_failed = pyqtSignal(str)

    def __init__(self, session: Session, auth_service: AuthService | None = None):
        super().__init__()
        self.session = session
        self.auth = auth_service or AuthService()

    def login(self, username: str, password: str) -> None:
        try:
            user: User = self.auth.login(username, password)
            self.session.login(user)              # remember who's logged in
            self.login_succeeded.emit(user)
        except AuthError as e:
            self.login_failed.emit(str(e))

    def register(self, username: str, email: str, password: str,
                 confirm: str) -> None:
        if password != confirm:
            self.register_failed.emit("Passwords do not match.")
            return
        try:
            user = self.auth.register(username, email, password)
            self.register_succeeded.emit(user)
        except AuthError as e:
            self.register_failed.emit(str(e))
