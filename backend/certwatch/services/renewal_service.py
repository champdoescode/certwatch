"""Asset renewal rules."""

from datetime import date
from typing import Protocol

from certwatch.clock import Clock
from certwatch.domain.asset import Asset
from certwatch.domain.renewal import NewRenewal, RenewalRequest
from certwatch.domain.renewal_errors import RenewalValidationError
from certwatch.services.expiry_date import require_expiry_date
from certwatch.services.renewal_messages import NEW_EXPIRY_MUST_BE_LATER


class AssetLookup(Protocol):
    def get_by_id(self, asset_id: int) -> Asset: ...


class RenewalWriter(Protocol):
    def record_renewal_and_update_expiry(self, new_renewal: NewRenewal) -> Asset: ...


class RenewalService:
    def __init__(
        self,
        assets: AssetLookup,
        writer: RenewalWriter,
        clock: Clock,
    ) -> None:
        self._assets = assets
        self._writer = writer
        self._clock = clock

    def renew_asset(self, request: RenewalRequest) -> Asset:
        asset = self._assets.get_by_id(request.asset_id)
        new_expiry_date = _require_later_expiry_date(
            request.new_expiry_date, asset.expiry_date
        )
        new_renewal = NewRenewal(
            asset_id=asset.id,
            old_expiry_date=asset.expiry_date,
            new_expiry_date=new_expiry_date,
            renewed_on=self._clock.today().isoformat(),
            note=request.note.strip(),
        )
        return self._writer.record_renewal_and_update_expiry(new_renewal)


def _require_later_expiry_date(new_expiry_date: str, current_expiry_date: str) -> str:
    cleaned_date = require_expiry_date(new_expiry_date)
    if date.fromisoformat(cleaned_date) <= date.fromisoformat(current_expiry_date):
        raise RenewalValidationError(NEW_EXPIRY_MUST_BE_LATER)
    return cleaned_date

