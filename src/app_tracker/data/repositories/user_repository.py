# src/app_tracker/data/repositories/user_repository.py
"""All SQL for the `users` table lives here. Returns User entities."""
from typing import Optional
from app_tracker.data.database import get_connection
from app_tracker.domain.user import User


class UserRepository:

    def create(self, user: User) -> User:
        """Insert a new user and return it with its new id filled in."""
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO users (username, email, password_hash)
                   VALUES (?, ?, ?)""",
                (user.username, user.email, user.password_hash),
            )
            user.id = cursor.lastrowid   # the id SQLite just assigned
        return user

    def get_by_username(self, username: str) -> Optional[User]:
        """Find one user by username, or None if not found."""
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
        return self._to_entity(row) if row else None

    def get_by_email(self, email: str) -> Optional[User]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
        return self._to_entity(row) if row else None

    @staticmethod
    def _to_entity(row) -> User:
        """Convert a database row into a User object."""
        return User(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            created_at=row["created_at"],
        )
