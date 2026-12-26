"""Clean and validate writable asset fields."""

from certwatch.domain.asset import AssetFields, AssetUpdate, NewAsset
from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.asset_values import ALLOWED_ASSET_TYPES, ALLOWED_ENVIRONMENTS
from certwatch.services.asset_messages import (
    ASSET_ENVIRONMENT_FIELD,
    ASSET_TYPE_FIELD,
    EMPTY_ASSET_NAME,
    EMPTY_SERVICE_NAME,
)
from certwatch.services.expiry_date import require_expiry_date


def as_new_asset(fields: AssetFields) -> NewAsset:
    cleaned_fields = clean_asset_fields(fields)
    return NewAsset(
        name=cleaned_fields.name,
        asset_type=cleaned_fields.asset_type,
        environment=cleaned_fields.environment,
        expiry_date=cleaned_fields.expiry_date,
        owner_id=cleaned_fields.owner_id,
        project_id=cleaned_fields.project_id,
        service_name=cleaned_fields.service_name,
        notes=cleaned_fields.notes,
    )


def as_asset_update(fields: AssetFields) -> AssetUpdate:
    cleaned_fields = clean_asset_fields(fields)
    return AssetUpdate(
        name=cleaned_fields.name,
        asset_type=cleaned_fields.asset_type,
        environment=cleaned_fields.environment,
        expiry_date=cleaned_fields.expiry_date,
        owner_id=cleaned_fields.owner_id,
        project_id=cleaned_fields.project_id,
        service_name=cleaned_fields.service_name,
        notes=cleaned_fields.notes,
    )


def clean_asset_fields(fields: AssetFields) -> AssetFields:
    return AssetFields(
        name=_require_text(fields.name, EMPTY_ASSET_NAME),
        asset_type=_clean_asset_type(fields.asset_type),
        environment=require_environment(fields.environment),
        expiry_date=require_expiry_date(fields.expiry_date),
        owner_id=fields.owner_id,
        project_id=fields.project_id,
        service_name=_require_text(fields.service_name, EMPTY_SERVICE_NAME),
        notes=fields.notes.strip(),
    )


def require_environment(environment: str) -> str:
    return _require_allowed_value(
        environment,
        ALLOWED_ENVIRONMENTS,
        _allowed_value_message(ASSET_ENVIRONMENT_FIELD, ALLOWED_ENVIRONMENTS),
    )


def _clean_asset_type(asset_type: str) -> str:
    return _require_allowed_value(
        asset_type,
        ALLOWED_ASSET_TYPES,
        _allowed_value_message(ASSET_TYPE_FIELD, ALLOWED_ASSET_TYPES),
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


def _allowed_value_message(field_name: str, allowed_values: tuple[str, ...]) -> str:
    allowed_list = ", ".join(allowed_values)
    return f"{field_name} must be {allowed_list}."
