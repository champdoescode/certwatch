"""Domain errors for owner management."""

from certwatch.errors import CertWatchError


class OwnerValidationError(CertWatchError):
    """Raised when owner input fails validation."""


class DuplicateOwnerEmailError(CertWatchError):
    """Raised when an owner email is already registered."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Owner email already exists: {email}")
        self.email = email


class OwnerNotFoundError(CertWatchError):
    """Raised when an owner id is not registered."""

    def __init__(self, owner_id: int) -> None:
        super().__init__(f"Owner not found: {owner_id}")
        self.owner_id = owner_id
