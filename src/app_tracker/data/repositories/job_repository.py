# src/app_tracker/data/repositories/job_repository.py
"""All SQL for the `job_applications` table."""
from typing import List, Optional
from app_tracker.data.database import get_connection
from app_tracker.domain.job_application import JobApplication


class JobRepository:

    def create(self, job: JobApplication) -> JobApplication:
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO job_applications
                   (user_id, company_name, job_title, location, job_link,
                    application_date, follow_up_date, status, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (job.user_id, job.company_name, job.job_title, job.location,
                 job.job_link, job.application_date, job.follow_up_date,
                 job.status, job.notes),
            )
            job.id = cursor.lastrowid
        return job

    def get_by_id(self, job_id: int) -> Optional[JobApplication]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM job_applications WHERE id = ?", (job_id,)
            ).fetchone()
        return self._to_entity(row) if row else None

    def list_by_user(self, user_id: int) -> List[JobApplication]:
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM job_applications
                   WHERE user_id = ? ORDER BY created_at DESC""",
                (user_id,),
            ).fetchall()
        return [self._to_entity(r) for r in rows]
    


    def search(self, user_id: int, *, company: str | None = None,
               job_title: str | None = None, status: str | None = None) -> list:
        """Filter a user's job applications. Optional partial-match filters."""
        query = "SELECT * FROM job_applications WHERE user_id = ?"
        params: list = [user_id]

        if company:
            query += " AND company_name LIKE ?"
            params.append(f"%{company}%")
        if job_title:
            query += " AND job_title LIKE ?"
            params.append(f"%{job_title}%")
        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY created_at DESC"
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._to_entity(r) for r in rows]


    def update(self, job: JobApplication) -> None:
        with get_connection() as conn:
            conn.execute(
                """UPDATE job_applications SET
                   company_name=?, job_title=?, location=?, job_link=?,
                   application_date=?, follow_up_date=?, status=?, notes=?
                   WHERE id=?""",
                (job.company_name, job.job_title, job.location, job.job_link,
                 job.application_date, job.follow_up_date, job.status,
                 job.notes, job.id),
            )

    def delete(self, job_id: int) -> None:
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM job_applications WHERE id = ?", (job_id,)
            )

    def count_by_status(self, user_id: int) -> dict[str, int]:
        """Return {status: count} for a user's job applications."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT status, COUNT(*) AS c
                   FROM job_applications
                   WHERE user_id = ? GROUP BY status""",
                (user_id,),
            ).fetchall()
        return {row["status"]: row["c"] for row in rows}
    
    
    def upcoming_followups(self, user_id: int, today: str, until: str) -> list:
        """Jobs whose follow-up date is between today and `until`,
        excluding finished ones (Offer/Rejected)."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM job_applications
                   WHERE user_id = ?
                     AND follow_up_date IS NOT NULL
                     AND follow_up_date BETWEEN ? AND ?
                     AND status NOT IN ('Offer', 'Rejected')
                   ORDER BY follow_up_date ASC""",
                (user_id, today, until),
            ).fetchall()
        return [self._to_entity(r) for r in rows]


    @staticmethod
    def _to_entity(row) -> JobApplication:
        return JobApplication(
            id=row["id"],
            user_id=row["user_id"],
            company_name=row["company_name"],
            job_title=row["job_title"],
            location=row["location"],
            job_link=row["job_link"],
            application_date=row["application_date"],
            follow_up_date=row["follow_up_date"],
            status=row["status"],
            notes=row["notes"],
            created_at=row["created_at"],
        )
