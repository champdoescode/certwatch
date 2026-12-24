"""Asset registration, listing, detail, and update rules."""

import re
from datetime import date
from typing import Protocol

from certwatch.domain.asset import (
    ALLOWED_ASSET_TYPES,
    ALLOWED_ENVIRONMENTS,
    Asset,
    AssetUpdate,
    AssetView,
    NewAsset,
)
from certwatch.domain.errors import AssetValidationError
from certwatch.domain.owner import Owner
from certwatch.repositories.asset_repository import AssetStore

EXPIRY_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class WritableAssetFields(Protocol):
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    service_name: str
    notes: str


class AssetService:
    def __init__(self, assets: AssetStore, owners: OwnerLookup) -> None:
        self._assets = assets
        self._owners = owners

    def add_asset(self, new_asset: NewAsset) -> Asset:
        cleaned_asset = _clean_new_asset(new_asset)
        self._owners.get_by_id(cleaned_asset.owner_id)
        return self._assets.add(cleaned_asset)

    def list_assets(self) -> list[AssetView]:
        return [self._to_view(asset) for asset in self._assets.list_all()]

    def get_asset(self, asset_id: int) -> AssetView:
        return self._to_view(self._assets.get_by_id(asset_id))

    def update_asset(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        self._assets.get_by_id(asset_id)
        cleaned_update = _clean_writable_fields(asset_update)
        self._owners.get_by_id(cleaned_update.owner_id)
        return self._assets.update(asset_id, cleaned_update)

    def _to_view(self, asset: Asset) -> AssetView:
        owner = self._owners.get_by_id(asset.owner_id)
        return _asset_view(asset, owner.name)


def _asset_view(asset: Asset, owner_name: str) -> AssetView:
    return AssetView(
        id=asset.id,
        name=asset.name,
        asset_type=asset.asset_type,
        environment=asset.environment,
        expiry_date=asset.expiry_date,
        owner_id=asset.owner_id,
        owner_name=owner_name,
        service_name=asset.service_name,
        notes=asset.notes,
        status=asset.status,
    )


def _clean_new_asset(new_asset: NewAsset) -> NewAsset:
    cleaned_fields = _clean_writable_fields(new_asset)
    return NewAsset(
        name=cleaned_fields.name,
        asset_type=cleaned_fields.asset_type,
        environment=cleaned_fields.environment,
        expiry_date=cleaned_fields.expiry_date,
        owner_id=cleaned_fields.owner_id,
        service_name=cleaned_fields.service_name,
        notes=cleaned_fields.notes,
    )


def _clean_writable_fields(fields: WritableAssetFields) -> AssetUpdate:
    return AssetUpdate(
        name=_require_text(fields.name, "Asset name must not be empty."),
        asset_type=_clean_asset_type(fields.asset_type),
        environment=_clean_environment(fields.environment),
        expiry_date=_require_expiry_date(fields.expiry_date),
        owner_id=fields.owner_id,
        service_name=_require_text(
            fields.service_name, "Service name must not be empty."
        ),
        notes=fields.notes.strip(),
    )


def _clean_asset_type(asset_type: str) -> str:
    return _require_allowed_value(
        asset_type,
        ALLOWED_ASSET_TYPES,
        _allowed_value_message("Asset type", ALLOWED_ASSET_TYPES),
    )


def _clean_environment(environment: str) -> str:
    return _require_allowed_value(
        environment,
        ALLOWED_ENVIRONMENTS,
        _allowed_value_message("Asset environment", ALLOWED_ENVIRONMENTS),
    )


def _require_text(value: str, error_message: str) -> str:
    cleaned_value = value.strip()
    if cleaned_value == "":
        raise AssetValidationError(error_message)
    return cleaned_value


def _require_allowed_value(
    value: str, allowed_values: tuple[str, ...], error_message: str
) -> str:
    cleaned_value = value.strip()
    if cleaned_value not in allowed_values:
        raise AssetValidationError(error_message)
    return cleaned_value


def _require_expiry_date(expiry_date: str) -> str:
    try:
        return _parse_expiry_date(expiry_date)
    except ValueError as error:
        raise AssetValidationError(
            "Expiry date must be a valid YYYY-MM-DD."
        ) from error


def _parse_expiry_date(expiry_date: str) -> str:
    cleaned_date = expiry_date.strip()
    if EXPIRY_DATE_PATTERN.fullmatch(cleaned_date) is None:
        raise ValueError(cleaned_date)
    date.fromisoformat(cleaned_date)
    return cleaned_date


def _allowed_value_message(field_name: str, allowed_values: tuple[str, ...]) -> str:
    allowed_list = ", ".join(allowed_values)
    return f"{field_name} must be {allowed_list}."
