"""Security utilities: Fernet token encryption and secret-redacting logging."""

import logging
import re
from typing import Iterable
from cryptography.fernet import Fernet, InvalidToken


def generate_fernet_key() -> str:
    """Generate a new URL-safe base64-encoded 32-byte Fernet key."""
    return Fernet.generate_key().decode("utf-8")


def encrypt_token(plaintext_token: str, encryption_key: str) -> str:
    """Encrypt a plaintext OAuth token using Fernet symmetric encryption."""
    if not plaintext_token:
        raise ValueError("plaintext_token must not be empty")
    if not encryption_key:
        raise ValueError("encryption_key must not be empty")

    fernet = Fernet(encryption_key.encode("utf-8"))
    return fernet.encrypt(plaintext_token.encode("utf-8")).decode("utf-8")


def decrypt_token(encrypted_token: str, encryption_key: str) -> str:
    """Decrypt a Fernet-encrypted OAuth token."""
    if not encrypted_token:
        raise ValueError("encrypted_token must not be empty")
    if not encryption_key:
        raise ValueError("encryption_key must not be empty")

    fernet = Fernet(encryption_key.encode("utf-8"))
    try:
        return fernet.decrypt(encrypted_token.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt token: invalid key or corrupted ciphertext") from exc


class SecretRedactingFilter(logging.Filter):
    """Logging filter that masks known secrets and Bearer tokens."""

    _BEARER_PATTERN = re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)

    def __init__(self, secrets: Iterable[str] | None = None) -> None:
        super().__init__()
        self._secrets = [s for s in (secrets or []) if s]

    def _redact(self, text: str) -> str:
        redacted = self._BEARER_PATTERN.sub(r"\1***REDACTED***", text)
        for secret in self._secrets:
            if secret in redacted:
                redacted = redacted.replace(secret, "***REDACTED***")
        return redacted

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        record.msg = self._redact(message)
        record.args = ()
        return True


def configure_logging(level: str = "INFO", secrets: Iterable[str] | None = None) -> logging.Logger:
    """Configure root logger with secret redaction enabled."""
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)

    redactor = SecretRedactingFilter(secrets=secrets)
    for handler in root_logger.handlers:
        handler.filters = [f for f in handler.filters if not isinstance(f, SecretRedactingFilter)]
        handler.addFilter(redactor)

    return root_logger