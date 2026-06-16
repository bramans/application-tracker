# src/app_tracker/data/repositories/document_repository.py
"""All SQL for the `documents` table."""
from typing import List, Optional
from app_tracker.data.database import get_connection
from app_tracker.domain.document import Document


class DocumentRepository:

    def create(self, doc: Document) -> Document:
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO documents (owner_type, owner_id, doc_type, file_path)
                   VALUES (?, ?, ?, ?)""",
                (doc.owner_type, doc.owner_id, doc.doc_type, doc.file_path),
            )
            doc.id = cursor.lastrowid
        return doc

    def list_for_owner(self, owner_type: str, owner_id: int) -> List[Document]:
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM documents
                   WHERE owner_type = ? AND owner_id = ?
                   ORDER BY created_at DESC""",
                (owner_type, owner_id),
            ).fetchall()
        return [self._to_entity(r) for r in rows]

    def get_by_id(self, doc_id: int) -> Optional[Document]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        return self._to_entity(row) if row else None

    def delete(self, doc_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))

    @staticmethod
    def _to_entity(row) -> Document:
        return Document(
            id=row["id"],
            owner_type=row["owner_type"],
            owner_id=row["owner_id"],
            doc_type=row["doc_type"],
            file_path=row["file_path"],
            created_at=row["created_at"],
        )
