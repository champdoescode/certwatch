"""Domain errors for demo seed."""

from certwatch.errors import CertWatchError


class DemoSeedError(CertWatchError):
    """Raised when sample demo data cannot be loaded as defined."""
