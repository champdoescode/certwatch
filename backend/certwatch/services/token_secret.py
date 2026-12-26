"""Create login tokens and store only their hashes."""

import hashlib
import secrets

TOKEN_BYTES = 32


def new_access_token() -> str:
    return secrets.token_urlsafe(TOKEN_BYTES)


def hash_access_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
