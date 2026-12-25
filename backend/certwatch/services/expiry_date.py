"""Validate YYYY-MM-DD expiry dates."""

from datetime import date

from certwatch.domain.asset_errors import AssetValidationError
from certwatch.services.asset_messages import EXPIRY_DATE_PATTERN, INVALID_EXPIRY_DATE


def require_expiry_date(expiry_date: str) -> str:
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
