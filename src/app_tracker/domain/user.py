# src/app_tracker/domain/user.py
"""Domain entity: a registered user. Pure data, no database knowledge."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    username: str
    email: str
    password_hash: str
    id: Optional[int] = None          # None until saved (DB assigns the id)
    created_at: Optional[str] = None
