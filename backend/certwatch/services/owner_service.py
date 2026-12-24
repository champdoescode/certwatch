"""Owner registration and listing rules."""

import re
from typing import Protocol

from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import DuplicateOwnerEmailError, OwnerValidationError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
EMPTY_OWNER_NAME = "Owner name must not be empty."
INVALID_OWNER_EMAIL = "Owner email must be a valid email address."


class OwnerStore(Protocol):
    def add(self, name: str, email: str) -> Owner: ...

    def list_all(self) -> list[Owner]: ...

    def email_exists(self, email: str) -> bool: ...

    def get_by_id(self, owner_id: int) -> Owner: ...


class OwnerService:
    def __init__(self, owners: OwnerStore) -> None:
        self._owners = owners

    def add_owner(self, name: str, email: str) -> Owner:
        cleaned_name = _require_name(name)
        cleaned_email = _require_email(email)
        if self._owners.email_exists(cleaned_email):
            raise DuplicateOwnerEmailError(cleaned_email)
        return self._owners.add(cleaned_name, cleaned_email)

    def list_owners(self) -> list[Owner]:
        return self._owners.list_all()


def _require_name(name: str) -> str:
    cleaned_name = name.strip()
    if cleaned_name == "":
        raise OwnerValidationError(EMPTY_OWNER_NAME)
    return cleaned_name


def _require_email(email: str) -> str:
    cleaned_email = email.strip().lower()
    if EMAIL_PATTERN.fullmatch(cleaned_email) is None:
        raise OwnerValidationError(INVALID_OWNER_EMAIL)
    return cleaned_email
