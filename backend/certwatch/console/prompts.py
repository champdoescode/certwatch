"""Shared console input helpers."""

from certwatch.domain.errors import AssetValidationError

OWNER_ID_ERROR = "Owner id must be a number."
ASSET_ID_ERROR = "Asset id must be a number."


def read_owner_id() -> int:
    return _read_numeric_id("Owner id: ", OWNER_ID_ERROR)


def read_asset_id() -> int:
    return _read_numeric_id("Asset id: ", ASSET_ID_ERROR)


def _read_numeric_id(prompt: str, error_message: str) -> int:
    raw_id = input(prompt).strip()
    try:
        return int(raw_id)
    except ValueError as error:
        raise AssetValidationError(error_message) from error
