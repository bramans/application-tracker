# src/app_tracker/services/security.py
"""
All cryptography lives here.

- Account passwords  -> bcrypt HASH (one-way, for verification only)
- Portal passwords   -> Fernet ENCRYPT/DECRYPT (two-way, must be readable)
"""
import bcrypt
from pathlib import Path
from cryptography.fernet import Fernet
from app_tracker.config import DATA_DIR


# ---------- Account password hashing (bcrypt) ----------

def hash_password(plain_password: str) -> str:
    """Turn a plain password into a one-way bcrypt hash (safe to store)."""
    # bcrypt works on bytes; it generates and embeds a random salt automatically.
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")   # store as text in the DB


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check a typed password against the stored hash. Returns True/False."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        stored_hash.encode("utf-8"),
    )


# ---------- Portal password encryption (Fernet) ----------

_KEY_PATH = Path(DATA_DIR) / "secret.key"


def _load_or_create_key() -> bytes:
    """
    Load the encryption key, creating it once on first run.
    This key lives in the user's local app-data folder and is in .gitignore
    (*.key), so it is NEVER committed to GitHub.
    """
    if _KEY_PATH.exists():
        return _KEY_PATH.read_bytes()
    key = Fernet.generate_key()
    _KEY_PATH.write_bytes(key)
    return key


_fernet = Fernet(_load_or_create_key())


def encrypt_text(plain: str) -> str:
    """Encrypt a portal password (reversible)."""
    if not plain:
        return ""
    return _fernet.encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_text(token: str) -> str:
    """Decrypt a stored portal password back to plain text."""
    if not token:
        return ""
    return _fernet.decrypt(token.encode("utf-8")).decode("utf-8")
