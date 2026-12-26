"""Checks for password hashing."""

from certwatch.services.password_hash import hash_password, password_matches

PASSWORD = "owner-pass"
OTHER_PASSWORD = "other-pass"


def test_hash_password_does_not_store_the_plain_password() -> None:
    stored_hash = hash_password(PASSWORD)

    assert stored_hash != PASSWORD
    assert PASSWORD not in stored_hash


def test_password_matches_accepts_the_original_password() -> None:
    stored_hash = hash_password(PASSWORD)

    assert password_matches(PASSWORD, stored_hash) is True


def test_password_matches_rejects_a_different_password() -> None:
    stored_hash = hash_password(PASSWORD)

    assert password_matches(OTHER_PASSWORD, stored_hash) is False
