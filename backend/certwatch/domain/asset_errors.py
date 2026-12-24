"""Domain errors for asset management."""

from certwatch.errors import CertWatchError


class AssetValidationError(CertWatchError):
    """Raised when asset input fails validation."""


class AssetNotFoundError(CertWatchError):
    """Raised when an asset id is not registered."""

    def __init__(self, asset_id: int) -> None:
        super().__init__(f"Asset not found: {asset_id}")
        self.asset_id = asset_id
