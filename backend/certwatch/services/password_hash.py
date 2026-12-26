"""Hash and verify login passwords."""

import hashlib
import hmac
import secrets

HASH_NAME = "sha256"
SALT_BYTES = 16
HASH_ITERATIONS = 200_000
HASH_SEPARATOR = "$"
PASSWORD_HASH_PREFIX = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    salt = secrets.token_hex(SALT_BYTES)
    digest = _password_digest(password, salt)
    return HASH_SEPARATOR.join(
        (PASSWORD_HASH_PREFIX, str(HASH_ITERATIONS), salt, digest)
    )


def password_matches(password: str, stored_hash: str) -> bool:
    parsed = _parsed_hash(stored_hash)
    if parsed is None:
        return False
    iterations, salt, expected_digest = parsed
    actual_digest = _password_digest(password, salt, iterations)
    return hmac.compare_digest(actual_digest, expected_digest)


def _password_digest(
    password: str, salt: str, iterations: int = HASH_ITERATIONS
) -> str:
    digest = hashlib.pbkdf2_hmac(
        HASH_NAME,
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    )
    return digest.hex()


def _parsed_hash(stored_hash: str) -> tuple[int, str, str] | None:
    parts = stored_hash.split(HASH_SEPARATOR)
    if len(parts) != 4 or parts[0] != PASSWORD_HASH_PREFIX:
        return None
    try:
        iterations = int(parts[1])
    except ValueError:
        return None
    return iterations, parts[2], parts[3]
