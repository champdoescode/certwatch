"""Validation messages and patterns for asset rules."""

import re

EXPIRY_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EMPTY_ASSET_NAME = "Asset name must not be empty."
EMPTY_SERVICE_NAME = "Service name must not be empty."
INVALID_EXPIRY_DATE = "Expiry date must be a valid YYYY-MM-DD."
ASSET_TYPE_FIELD = "Asset type"
ASSET_ENVIRONMENT_FIELD = "Asset environment"
