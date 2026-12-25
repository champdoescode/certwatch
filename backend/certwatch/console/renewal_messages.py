"""Console copy for asset renewal."""

NEW_EXPIRY_PROMPT = "New expiry date (YYYY-MM-DD): "
RENEWAL_NOTE_PROMPT = "Renewal note (optional): "
RENEWED_ACTION = "Renewed"
NO_RENEWAL_HISTORY_MESSAGE = "No renewal history for this asset."
RENEWAL_HISTORY_HEADING = "Renewal history for {asset_name} (#{asset_id}):"
RENEWAL_HISTORY_ROW = (
    "{position}. {old_expiry_date} -> {new_expiry_date} | "
    "renewed on {renewed_on} | {note}"
)
FIRST_HISTORY_POSITION = 1
