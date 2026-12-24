"""Shared console input helpers."""

from certwatch.domain.errors import AssetValidationError

OWNER_ID_ERROR = "Owner id must be a number."
ASSET_ID_ERROR = "Asset id must be a number."


def read_owner_id() -> int:
    return _read_numeric_id("Owner id: ", OWNER_ID_ERROR)


def read_asset_id() -> int:
    return _read_numeric_id("Asset id: ", ASSET_ID_ERROR)


def read_text_keeping_current(prompt: str, current_value: str) -> str:
    entered_value = input(f"{prompt} [{current_value}]: ")
    if entered_value == "":
        return current_value
    return entered_value


def read_owner_id_keeping_current(current_owner_id: int) -> int:
    raw_id = input(f"Owner id [{current_owner_id}]: ").strip()
    if raw_id == "":
        return current_owner_id
    return _parse_numeric_id(raw_id, OWNER_ID_ERROR)


def _read_numeric_id(prompt: str, error_message: str) -> int:
    return _parse_numeric_id(input(prompt).strip(), error_message)


def _parse_numeric_id(raw_id: str, error_message: str) -> int:
    try:
        return int(raw_id)
    except ValueError as error:
        raise AssetValidationError(error_message) from error
