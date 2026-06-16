# src/app_tracker/domain/document.py
"""Domain entity: a document attached to a master or job application."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Document:
    owner_type: str      # 'master' | 'job'
    owner_id: int
    doc_type: str        # e.g. 'application_pdf', 'cv', 'cover_letter'
    file_path: str
    id: Optional[int] = None
    created_at: Optional[str] = None
