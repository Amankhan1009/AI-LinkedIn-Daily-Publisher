# Testing Guide

## Running Unit & Offline Tests
```bash
source .venv/bin/activate
pytest -v
```

## Current Test Suites
- `tests/test_security.py`: Verifies Fernet encryption/decryption roundtrip, invalid key rejection, and `SecretRedactingFilter` log masking.
- `tests/test_db_repository.py`: Verifies `schema.sql` table/extension definitions and 19 unique AI categories.
