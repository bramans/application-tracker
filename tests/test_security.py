# tests/test_security.py
from app_tracker.services.security import (
    hash_password, verify_password, encrypt_text, decrypt_text
)


def test_password_hash_is_not_plaintext():
    h = hash_password("mySecret123")
    assert h != "mySecret123"          # never stored in the clear
    assert len(h) > 20                  # bcrypt hashes are long


def test_password_verify_correct_and_wrong():
    h = hash_password("mySecret123")
    assert verify_password("mySecret123", h) is True
    assert verify_password("wrongpass", h) is False


def test_same_password_produces_different_hashes():
    # bcrypt salts each hash, so two hashes of the same password differ
    assert hash_password("abc12345") != hash_password("abc12345")


def test_portal_password_encrypt_roundtrip():
    secret = "CarthagePortal!#"
    token = encrypt_text(secret)
    assert token != secret              # stored encrypted
    assert decrypt_text(token) == secret  # but recoverable
