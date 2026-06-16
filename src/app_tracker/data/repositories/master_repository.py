# src/app_tracker/data/repositories/master_repository.py
"""All SQL for the `master_applications` table."""
from typing import List, Optional
from app_tracker.data.database import get_connection
from app_tracker.domain.master_application import MasterApplication


class MasterRepository:

    def create(self, app: MasterApplication) -> MasterApplication:
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO master_applications
                   (user_id, master_name, faculty_name, university_name,
                    application_type, submission_date, deadline, status,
                    portal_url, portal_username, portal_password_enc,
                    notes, comments)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (app.user_id, app.master_name, app.faculty_name,
                 app.university_name, app.application_type, app.submission_date,
                 app.deadline, app.status, app.portal_url, app.portal_username,
                 app.portal_password_enc, app.notes, app.comments),
            )
            app.id = cursor.lastrowid
        return app

    def get_by_id(self, app_id: int) -> Optional[MasterApplication]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM master_applications WHERE id = ?", (app_id,)
            ).fetchone()
        return self._to_entity(row) if row else None

    def list_by_user(self, user_id: int) -> List[MasterApplication]:
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM master_applications
                   WHERE user_id = ? ORDER BY created_at DESC""",
                (user_id,),
            ).fetchall()
        return [self._to_entity(r) for r in rows]
    


    def search(self, user_id: int, *, university: str | None = None,
               faculty: str | None = None, master_name: str | None = None,
               status: str | None = None) -> list:
        """
        Filter a user's master applications. Each filter is optional;
        only the ones provided are applied. Uses LIKE for partial matches.
        """
        query = "SELECT * FROM master_applications WHERE user_id = ?"
        params: list = [user_id]

        if university:
            query += " AND university_name LIKE ?"
            params.append(f"%{university}%")
        if faculty:
            query += " AND faculty_name LIKE ?"
            params.append(f"%{faculty}%")
        if master_name:
            query += " AND master_name LIKE ?"
            params.append(f"%{master_name}%")
        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY created_at DESC"
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._to_entity(r) for r in rows]


    def update(self, app: MasterApplication) -> None:
        with get_connection() as conn:
            conn.execute(
                """UPDATE master_applications SET
                   master_name=?, faculty_name=?, university_name=?,
                   application_type=?, submission_date=?, deadline=?, status=?,
                   portal_url=?, portal_username=?, portal_password_enc=?,
                   notes=?, comments=?
                   WHERE id=?""",
                (app.master_name, app.faculty_name, app.university_name,
                 app.application_type, app.submission_date, app.deadline,
                 app.status, app.portal_url, app.portal_username,
                 app.portal_password_enc, app.notes, app.comments, app.id),
            )

    def delete(self, app_id: int) -> None:
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM master_applications WHERE id = ?", (app_id,)
            )

    def count_by_status(self, user_id: int) -> dict[str, int]:
        """Return {status: count} for a user's master applications."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT status, COUNT(*) AS c
                   FROM master_applications
                   WHERE user_id = ? GROUP BY status""",
                (user_id,),
            ).fetchall()
        return {row["status"]: row["c"] for row in rows}

    def count_by_month(self, user_id: int) -> dict[str, int]:
        """Return {YYYY-MM: count} based on submission_date (for trends)."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT substr(submission_date, 1, 7) AS ym, COUNT(*) AS c
                   FROM master_applications
                   WHERE user_id = ? AND submission_date IS NOT NULL
                   GROUP BY ym ORDER BY ym""",
                (user_id,),
            ).fetchall()
        return {row["ym"]: row["c"] for row in rows}
    

    def upcoming_deadlines(self, user_id: int, today: str, until: str) -> list:
        """Masters whose deadline is between today and `until` (inclusive),
        excluding ones already finished (Accepted/Rejected)."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM master_applications
                   WHERE user_id = ?
                     AND deadline IS NOT NULL
                     AND deadline BETWEEN ? AND ?
                     AND status NOT IN ('Accepted', 'Rejected')
                   ORDER BY deadline ASC""",
                (user_id, today, until),
            ).fetchall()
        return [self._to_entity(r) for r in rows]



    @staticmethod
    def _to_entity(row) -> MasterApplication:
        return MasterApplication(
            id=row["id"],
            user_id=row["user_id"],
            master_name=row["master_name"],
            faculty_name=row["faculty_name"],
            university_name=row["university_name"],
            application_type=row["application_type"],
            submission_date=row["submission_date"],
            deadline=row["deadline"],
            status=row["status"],
            portal_url=row["portal_url"],
            portal_username=row["portal_username"],
            portal_password_enc=row["portal_password_enc"],
            notes=row["notes"],
            comments=row["comments"],
            created_at=row["created_at"],
        )
