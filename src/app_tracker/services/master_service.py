# src/app_tracker/services/master_service.py
"""
Business logic for Master's applications: validation + coordinating the
repository and the portal-password encryption.
"""
from app_tracker.domain.master_application import MasterApplication
from app_tracker.data.repositories.master_repository import MasterRepository
from app_tracker.services.security import encrypt_text, decrypt_text


class MasterServiceError(Exception):
    """Validation or business-rule problem."""


VALID_STATUSES = ("Draft", "Submitted", "In Process",
                  "Accepted", "Waiting List", "Rejected")
VALID_TYPES = ("Research", "Professional")


class MasterService:
    def __init__(self, repo: MasterRepository | None = None):
        self.repo = repo or MasterRepository()

    def create(self, app: MasterApplication, portal_password_plain: str = "") -> MasterApplication:
        self._validate(app)
        # Encrypt the portal password before storing (two-way, recoverable)
        app.portal_password_enc = encrypt_text(portal_password_plain)
        return self.repo.create(app)

    def update(self, app: MasterApplication, portal_password_plain: str | None = None) -> None:
        self._validate(app)
        if portal_password_plain is not None:
            app.portal_password_enc = encrypt_text(portal_password_plain)
        self.repo.update(app)

    def delete(self, app_id: int) -> None:
        self.repo.delete(app_id)

    def list_for_user(self, user_id: int) -> list[MasterApplication]:
        return self.repo.list_by_user(user_id)

    def search(self, user_id: int, **filters) -> list[MasterApplication]:
        return self.repo.search(user_id, **filters)

    def reveal_portal_password(self, app: MasterApplication) -> str:
        """Decrypt the stored portal password for display."""
        return decrypt_text(app.portal_password_enc or "")

    @staticmethod
    def _validate(app: MasterApplication) -> None:
        if not app.master_name or not app.master_name.strip():
            raise MasterServiceError("Master name is required.")
        if app.application_type and app.application_type not in VALID_TYPES:
            raise MasterServiceError("Invalid application type.")
        if app.status not in VALID_STATUSES:
            raise MasterServiceError("Invalid status.")
