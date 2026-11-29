"""AES-256-GCM encryption and SHA-256 hashing utilities."""

import base64
import hashlib
import os
import secrets
import string
from typing import Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import get_settings


def _get_aes_key() -> bytes:
    """Decode 32-byte AES key from settings."""
    key = base64.b64decode(get_settings().ENCRYPTION_KEY)
    if len(key) != 32:
        raise ValueError("ENCRYPTION_KEY must decode to exactly 32 bytes for AES-256")
    return key


def encrypt_data(plaintext: bytes) -> Tuple[bytes, bytes]:
    """Encrypt with AES-256-GCM. Returns (ciphertext_with_tag, nonce)."""
    nonce = os.urandom(12)
    aesgcm = AESGCM(_get_aes_key())
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return ciphertext, nonce


def decrypt_data(ciphertext: bytes, nonce: bytes) -> bytes:
    aesgcm = AESGCM(_get_aes_key())
    return aesgcm.decrypt(nonce, ciphertext, None)


def encrypt_text(text: str) -> str:
    """Encrypt string; returns base64(nonce + ciphertext)."""
    ct, nonce = encrypt_data(text.encode("utf-8"))
    return base64.b64encode(nonce + ct).decode("ascii")


def decrypt_text(encoded: str) -> str:
    raw = base64.b64decode(encoded)
    nonce, ct = raw[:12], raw[12:]
    return decrypt_data(ct, nonce).decode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def generate_secure_password(length: int = 16) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def analyze_password_strength(password: str) -> dict:
    """Simple password strength analysis for vault module."""
    score = 0
    feedback = []

    if len(password) >= 8:
        score += 20
    else:
        feedback.append("Use at least 8 characters")

    if len(password) >= 12:
        score += 15
    if any(c.isupper() for c in password):
        score += 15
    else:
        feedback.append("Add uppercase letters")
    if any(c.islower() for c in password):
        score += 15
    else:
        feedback.append("Add lowercase letters")
    if any(c.isdigit() for c in password):
        score += 15
    else:
        feedback.append("Add numbers")
    if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        score += 20
    else:
        feedback.append("Add special characters")

    score = min(score, 100)
    if score >= 80:
        label = "Strong"
    elif score >= 50:
        label = "Medium"
    else:
        label = "Weak"

    return {"score": score, "label": label, "feedback": feedback}
