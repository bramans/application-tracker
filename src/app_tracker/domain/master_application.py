# src/app_tracker/domain/master_application.py
"""Domain entity: a Master's degree application."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class MasterApplication:
    user_id: int
    master_name: str
    faculty_name: Optional[str] = None
    university_name: Optional[str] = None
    application_type: Optional[str] = None   # 'Research' | 'Professional'
    submission_date: Optional[str] = None    # ISO date 'YYYY-MM-DD'
    deadline: Optional[str] = None
    status: str = "Draft"
    portal_url: Optional[str] = None
    portal_username: Optional[str] = None
    portal_password_enc: Optional[str] = None
    notes: Optional[str] = None
    comments: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[str] = None
