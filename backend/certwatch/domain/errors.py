"""Domain errors for owner and asset management."""


class OwnerValidationError(ValueError):
    """Raised when owner input fails validation."""


class DuplicateOwnerEmailError(ValueError):
    """Raised when an owner email is already registered."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Owner email already exists: {email}")
        self.email = email


class OwnerNotFoundError(ValueError):
    """Raised when an owner id is not registered."""

    def __init__(self, owner_id: int) -> None:
        super().__init__(f"Owner not found: {owner_id}")
        self.owner_id = owner_id


class AssetValidationError(ValueError):
    """Raised when asset input fails validation."""


class AssetNotFoundError(ValueError):
    """Raised when an asset id is not registered."""

    def __init__(self, asset_id: int) -> None:
        super().__init__(f"Asset not found: {asset_id}")
        self.asset_id = asset_id
