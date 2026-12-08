"""Unit tests for Fernet encryption and log secret redaction."""

import logging
import pytest
from src.utils.security import (
    SecretRedactingFilter,
    decrypt_token,
    encrypt_token,
    generate_fernet_key,
)


def test_encrypt_and_decrypt_roundtrip() -> None:
    key = generate_fernet_key()
    original = "AQV_sample_linkedin_access_token_12345"
    encrypted = encrypt_token(original, key)

    assert encrypted != original
    assert decrypt_token(encrypted, key) == original


def test_decrypt_with_wrong_key_raises() -> None:
    key1 = generate_fernet_key()
    key2 = generate_fernet_key()
    encrypted = encrypt_token("secret-token", key1)

    with pytest.raises(ValueError, match="Failed to decrypt token"):
        decrypt_token(encrypted, key2)


def test_secret_redacting_filter_masks_secrets_and_bearer() -> None:
    secret_key = "super-secret-tavily-key"
    log_filter = SecretRedactingFilter(secrets=[secret_key])

    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Using key %s with header Authorization: Bearer abc.def.ghi",
        args=(secret_key,),
        exc_info=None,
    )

    assert log_filter.filter(record) is True
    assert secret_key not in record.msg
    assert "abc.def.ghi" not in record.msg
    assert "***REDACTED***" in record.msg