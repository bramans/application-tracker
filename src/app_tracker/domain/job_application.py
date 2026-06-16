# src/app_tracker/domain/job_application.py
"""Domain entity: a job application."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class JobApplication:
    user_id: int
    company_name: str
    job_title: str
    location: Optional[str] = None
    job_link: Optional[str] = None
    application_date: Optional[str] = None
    follow_up_date: Optional[str] = None
    status: str = "Saved"
    notes: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[str] = None
