"""Asset registration, listing, detail, and update rules."""

from datetime import date
from typing import Protocol

from certwatch.domain.asset import (
    Asset,
    AssetFields,
    AssetUpdate,
    AssetView,
    NewAsset,
)
from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.asset_values import ALLOWED_ASSET_TYPES, ALLOWED_ENVIRONMENTS
from certwatch.domain.owner import Owner
from certwatch.services.asset_messages import (
    ASSET_ENVIRONMENT_FIELD,
    ASSET_TYPE_FIELD,
    EMPTY_ASSET_NAME,
    EMPTY_SERVICE_NAME,
    EXPIRY_DATE_PATTERN,
    INVALID_EXPIRY_DATE,
)
from certwatch.services.expiry_classifier import ExpiryClassifier


class AssetStore(Protocol):
    def add(self, new_asset: NewAsset) -> Asset: ...

    def list_all(self) -> list[Asset]: ...

    def get_by_id(self, asset_id: int) -> Asset: ...

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset: ...


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class AssetService:
    def __init__(
        self,
        assets: AssetStore,
        owners: OwnerLookup,
        expiry: ExpiryClassifier,
    ) -> None:
        self._assets = assets
        self._owners = owners
        self._expiry = expiry

    def add_asset(self, new_asset: NewAsset) -> Asset:
        cleaned_asset = _as_new_asset(_clean_asset_fields(new_asset))
        self._require_owner(cleaned_asset.owner_id)
        return self._assets.add(cleaned_asset)

    def list_assets(self) -> list[AssetView]:
        owner_names: dict[int, str] = {}
        return [
            self._asset_view(asset, self._owner_name(asset.owner_id, owner_names))
            for asset in self._assets.list_all()
        ]

    def get_asset(self, asset_id: int) -> AssetView:
        return self._to_view(self._assets.get_by_id(asset_id))

    def update_asset(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        self._require_asset(asset_id)
        cleaned_update = _as_asset_update(_clean_asset_fields(asset_update))
        self._require_owner(cleaned_update.owner_id)
        return self._assets.update(asset_id, cleaned_update)

    def _to_view(self, asset: Asset) -> AssetView:
        owner = self._owners.get_by_id(asset.owner_id)
        return self._asset_view(asset, owner.name)

    def _asset_view(self, asset: Asset, owner_name: str) -> AssetView:
        classification = self._expiry.classify(asset.expiry_date)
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
            expiry_status=classification.expiry_status,
            days_until_expiry=classification.days_until_expiry,
        )

    def _require_owner(self, owner_id: int) -> None:
        self._owners.get_by_id(owner_id)

    def _require_asset(self, asset_id: int) -> None:
        self._assets.get_by_id(asset_id)

    def _owner_name(self, owner_id: int, owner_names: dict[int, str]) -> str:
        cached_name = owner_names.get(owner_id)
        if cached_name is not None:
            return cached_name
        owner_name = self._owners.get_by_id(owner_id).name
        owner_names[owner_id] = owner_name
        return owner_name


def _as_new_asset(fields: AssetFields) -> NewAsset:
    return NewAsset(
        name=fields.name,
        asset_type=fields.asset_type,
        environment=fields.environment,
        expiry_date=fields.expiry_date,
        owner_id=fields.owner_id,
        service_name=fields.service_name,
        notes=fields.notes,
    )


def _as_asset_update(fields: AssetFields) -> AssetUpdate:
    return AssetUpdate(
        name=fields.name,
        asset_type=fields.asset_type,
        environment=fields.environment,
        expiry_date=fields.expiry_date,
        owner_id=fields.owner_id,
        service_name=fields.service_name,
        notes=fields.notes,
    )


def _clean_asset_fields(fields: AssetFields) -> AssetFields:
    return AssetFields(
        name=_require_text(fields.name, EMPTY_ASSET_NAME),
        asset_type=_clean_asset_type(fields.asset_type),
        environment=_clean_environment(fields.environment),
        expiry_date=_require_expiry_date(fields.expiry_date),
        owner_id=fields.owner_id,
        service_name=_require_text(fields.service_name, EMPTY_SERVICE_NAME),
        notes=fields.notes.strip(),
    )


def _clean_asset_type(asset_type: str) -> str:
    return _require_allowed_value(
        asset_type,
        ALLOWED_ASSET_TYPES,
        _allowed_value_message(ASSET_TYPE_FIELD, ALLOWED_ASSET_TYPES),
    )


def _clean_environment(environment: str) -> str:
    return _require_allowed_value(
        environment,
        ALLOWED_ENVIRONMENTS,
        _allowed_value_message(ASSET_ENVIRONMENT_FIELD, ALLOWED_ENVIRONMENTS),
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
        raise AssetValidationError(INVALID_EXPIRY_DATE) from error


def _parse_expiry_date(expiry_date: str) -> str:
    cleaned_date = expiry_date.strip()
    if EXPIRY_DATE_PATTERN.fullmatch(cleaned_date) is None:
        raise ValueError(cleaned_date)
    date.fromisoformat(cleaned_date)
    return cleaned_date


def _allowed_value_message(field_name: str, allowed_values: tuple[str, ...]) -> str:
    allowed_list = ", ".join(allowed_values)
    return f"{field_name} must be {allowed_list}."
