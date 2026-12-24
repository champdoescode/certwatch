"""Shared console input helpers."""

from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.owner_errors import OwnerValidationError

OWNER_ID_PROMPT = "Owner id: "
ASSET_ID_PROMPT = "Asset id: "
OWNER_ID_ERROR = "Owner id must be a number."
ASSET_ID_ERROR = "Asset id must be a number."
KEEP_CURRENT_PROMPT = "{prompt} [{current_value}]: "
KEEP_CURRENT_OWNER_PROMPT = "Owner id [{current_owner_id}]: "


def read_owner_id() -> int:
    return _parse_owner_id(input(OWNER_ID_PROMPT).strip())


def read_asset_id() -> int:
    return _parse_asset_id(input(ASSET_ID_PROMPT).strip())


def read_text_keeping_current(prompt: str, current_value: str) -> str:
    entered_value = input(
        KEEP_CURRENT_PROMPT.format(prompt=prompt, current_value=current_value)
    )
    if entered_value == "":
        return current_value
    return entered_value


def read_owner_id_keeping_current(current_owner_id: int) -> int:
    raw_id = input(
        KEEP_CURRENT_OWNER_PROMPT.format(current_owner_id=current_owner_id)
    ).strip()
    if raw_id == "":
        return current_owner_id
    return _parse_owner_id(raw_id)


def _parse_owner_id(raw_id: str) -> int:
    try:
        return int(raw_id)
    except ValueError as error:
        raise OwnerValidationError(OWNER_ID_ERROR) from error


def _parse_asset_id(raw_id: str) -> int:
    try:
        return int(raw_id)
    except ValueError as error:
        raise AssetValidationError(ASSET_ID_ERROR) from error
