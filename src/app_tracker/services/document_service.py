# src/app_tracker/services/document_service.py
"""
Business logic for documents: copies uploaded files into the app's managed
folder, records them in the DB, opens them, and deletes both row + file.
"""
import os
import shutil
import uuid
import subprocess
import sys
from pathlib import Path
from app_tracker.config import DOCS_DIR
from app_tracker.domain.document import Document
from app_tracker.data.repositories.document_repository import DocumentRepository


class DocumentServiceError(Exception):
    pass


class DocumentService:
    def __init__(self, repo: DocumentRepository | None = None):
        self.repo = repo or DocumentRepository()

    def attach(self, owner_type: str, owner_id: int, doc_type: str,
               source_path: str) -> Document:
        """Copy a file into the managed folder and record it."""
        src = Path(source_path)
        if not src.exists():
            raise DocumentServiceError("Selected file does not exist.")

        # Build a unique, collision-proof filename: <uuid>_<originalname>
        safe_name = f"{uuid.uuid4().hex}_{src.name}"
        dest = Path(DOCS_DIR) / safe_name
        try:
            shutil.copy2(src, dest)          # copy2 preserves metadata
        except OSError as e:
            raise DocumentServiceError(f"Could not copy file: {e}")

        doc = Document(
            owner_type=owner_type,
            owner_id=owner_id,
            doc_type=doc_type,
            file_path=str(dest),
        )
        return self.repo.create(doc)

    def list_for(self, owner_type: str, owner_id: int) -> list[Document]:
        return self.repo.list_for_owner(owner_type, owner_id)

    def open_document(self, doc: Document) -> None:
        """Open a stored file with the OS default application."""
        path = doc.file_path
        if not os.path.exists(path):
            raise DocumentServiceError("File is missing on disk.")
        # Cross-platform 'open with default app'
        if sys.platform.startswith("win"):
            os.startfile(path)                       # Windows
        elif sys.platform == "darwin":
            subprocess.run(["open", path])           # macOS
        else:
            subprocess.run(["xdg-open", path])       # Linux

    def delete(self, doc: Document) -> None:
        """Remove the DB row AND the file from disk."""
        try:
            if doc.file_path and os.path.exists(doc.file_path):
                os.remove(doc.file_path)
        except OSError:
            pass  # if the file is already gone, still remove the DB row
        if doc.id is not None:
            self.repo.delete(doc.id)
