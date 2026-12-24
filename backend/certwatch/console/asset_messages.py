"""Console copy for asset actions."""

from certwatch.domain.asset_values import ALLOWED_ASSET_TYPES, ALLOWED_ENVIRONMENTS

ASSET_TYPE_PROMPT = f"Type ({' / '.join(ALLOWED_ASSET_TYPES)})"
ENVIRONMENT_PROMPT = f"Environment ({' / '.join(ALLOWED_ENVIRONMENTS)})"
EXPIRY_DATE_PROMPT = "Expiry date (YYYY-MM-DD)"
NAME_PROMPT = "Name"
SERVICE_NAME_PROMPT = "Service name"
NOTES_PROMPT = "Notes (optional)"
OWNERS_HEADING = "Owners:"
ASSETS_HEADING = "Assets:"
NO_ASSETS_MESSAGE = "No assets yet."
NEED_OWNER_MESSAGE = "Add an owner before adding an asset."
ADD_NAME_PROMPT = "Name: "
ADD_SERVICE_PROMPT = "Service name: "
ADD_NOTES_PROMPT = "Notes (optional): "
SAVED_ACTION = "Saved"
UPDATED_ACTION = "Updated"
