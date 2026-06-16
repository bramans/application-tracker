# src/app_tracker/services/auth_service.py
"""
Authentication use cases: register, login.
This is the SERVICE layer: it enforces business rules (validation,
uniqueness, password policy) and coordinates the repository + security.
It knows nothing about PyQt.
"""
import re
from app_tracker.domain.user import User
from app_tracker.data.repositories.user_repository import UserRepository
from app_tracker.services.security import hash_password, verify_password


# --- Custom exceptions: let the UI show precise messages ---
class AuthError(Exception):
    """Base class for authentication problems."""


class ValidationError(AuthError):
    """Input failed a validation rule."""


class UserAlreadyExistsError(AuthError):
    """Username or email is already taken."""


class InvalidCredentialsError(AuthError):
    """Login username/password did not match."""


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthService:
    def __init__(self, user_repo: UserRepository | None = None):
        # Dependency injection: default to the real repo, but allow passing
        # a fake one in tests. This is why the service is testable.
        self.users = user_repo or UserRepository()

    def register(self, username: str, email: str, password: str) -> User:
        # 1. Validate inputs (business rules)
        username = (username or "").strip()
        email = (email or "").strip().lower()

        if len(username) < 3:
            raise ValidationError("Username must be at least 3 characters.")
        if not _EMAIL_RE.match(email):
            raise ValidationError("Please enter a valid email address.")
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters.")

        # 2. Enforce uniqueness
        if self.users.get_by_username(username):
            raise UserAlreadyExistsError("That username is already taken.")
        if self.users.get_by_email(email):
            raise UserAlreadyExistsError("That email is already registered.")

        # 3. Hash the password and persist
        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
        )
        return self.users.create(user)

    def login(self, username: str, password: str) -> User:
        username = (username or "").strip()
        user = self.users.get_by_username(username)

        # Always verify even if user is None? Here we keep it simple and
        # return a generic error so we never reveal WHICH part was wrong.
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid username or password.")

        return user
