"""Domain models and errors."""

from certwatch.domain.errors import DuplicateOwnerEmailError, OwnerValidationError
from certwatch.domain.owner import Owner

__all__ = [
    "DuplicateOwnerEmailError",
    "Owner",
    "OwnerValidationError",
]
