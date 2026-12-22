"""Owner registration and listing rules."""

import re

from certwatch.domain.errors import DuplicateOwnerEmailError, OwnerValidationError
from certwatch.domain.owner import Owner
from certwatch.repositories.owner_repository import OwnerStore

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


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
        raise OwnerValidationError("Owner name must not be empty.")
    return cleaned_name


def _require_email(email: str) -> str:
    cleaned_email = email.strip().lower()
    if EMAIL_PATTERN.fullmatch(cleaned_email) is None:
        raise OwnerValidationError("Owner email must be a valid email address.")
    return cleaned_email
