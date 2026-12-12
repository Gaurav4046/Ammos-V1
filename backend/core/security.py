"""
YDB AI Agency OS — Production Security & Authenticated AES-256-GCM Encryption Engine
Provides authenticated AES-256-GCM symmetric encryption and decryption helpers for sensitive secrets at rest.
"""

import base64
import hashlib
import os
from typing import Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from backend.config import settings


class SecretEncryptionEngine:
    """Authenticated AES-256-GCM secret key encryption and decryption vault helper."""

    _VERSION_PREFIX = "v1:"

    def __init__(self, master_key: Optional[str] = None):
        key_material = (
            master_key
            or os.environ.get("SECRET_KEY")
            or os.environ.get("JWT_SECRET")
            or settings.SECRET_KEY
        )
        # Derive a fixed 256-bit AES key via SHA-256 domain separation
        self.key = hashlib.sha256(f"ammos-aes256-gcm:{key_material}".encode("utf-8")).digest()
        self._aesgcm = AESGCM(self.key)

    def encrypt_secret(self, raw_secret: str) -> str:
        """Encrypt secret string with a fresh 96-bit nonce and 128-bit authentication tag."""
        if not raw_secret:
            return ""
        nonce = os.urandom(12)
        ciphertext = self._aesgcm.encrypt(nonce, raw_secret.encode("utf-8"), None)
        payload = base64.urlsafe_b64encode(nonce + ciphertext).decode("utf-8")
        return f"{self._VERSION_PREFIX}{payload}"

    def decrypt_secret(self, encrypted_secret: str) -> str:
        """Decrypt and authenticate AES-256-GCM payload back to raw secret string."""
        if not encrypted_secret:
            return ""
        if not encrypted_secret.startswith(self._VERSION_PREFIX):
            raise ValueError("Unsupported or unauthenticated ciphertext format.")
        raw = base64.urlsafe_b64decode(encrypted_secret[len(self._VERSION_PREFIX):].encode("utf-8"))
        if len(raw) < 28:  # 12-byte nonce + minimum 16-byte GCM tag
            raise ValueError("Corrupted encrypted secret payload.")
        nonce, ciphertext = raw[:12], raw[12:]
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")


secret_vault = SecretEncryptionEngine()
