"""Domain errors for renewal management."""

from certwatch.errors import CertWatchError


class RenewalValidationError(CertWatchError):
    """Raised when renewal input fails validation."""
