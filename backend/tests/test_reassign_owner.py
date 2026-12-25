"""Checks for asset owner reassignment rules."""

import pytest

from certwatch.domain.asset import Asset
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.asset_values import (
    ASSET_TYPE_CERTIFICATE,
    ENVIRONMENT_PROD,
    LIFECYCLE_STATUS_ACTIVE,
)
from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.domain.renewal import RenewalRequest
from certwatch.services.asset_service import AssetService
from certwatch.services.renewal_service import RenewalService
from tests.asset_builders import (
    DEFAULT_ASSET_NAME,
    DEFAULT_EXPIRY_DATE,
    DEFAULT_SERVICE_NAME,
    valid_new_asset,
)
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    asset_service,
)
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerLookup
from tests.renewal_fakes import InMemoryRenewalStore

FIRST_OWNER_ID = 1
SECOND_OWNER_ID = 2
MISSING_ASSET_ID = 9
MISSING_OWNER_ID = 7
ORIGINAL_NOTES = "rotate before Friday"
LATER_EXPIRY_DATE = "2027-06-01"
RENEWAL_NOTE = "rotated after audit"
BOB_NAME = "Bob Security"
ALICE_NAME = "Alice Platform"
ALICE_EMAIL = "alice@example.com"
BOB_EMAIL = "bob@example.com"


def test_reassign_owner_changes_the_owner_id() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.owner_id == SECOND_OWNER_ID


def test_reassign_owner_refreshes_the_owner_name() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())
    service.reassign_owner(saved.id, SECOND_OWNER_ID)

    asset = service.get_asset(saved.id)

    assert asset.owner_name == BOB_NAME


def test_reassign_owner_keeps_the_same_id() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.id == saved.id


def test_reassign_owner_keeps_the_asset_name() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.name == DEFAULT_ASSET_NAME


def test_reassign_owner_keeps_the_asset_type() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.asset_type == ASSET_TYPE_CERTIFICATE


def test_reassign_owner_keeps_the_environment() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.environment == ENVIRONMENT_PROD


def test_reassign_owner_keeps_the_expiry_date() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.expiry_date == DEFAULT_EXPIRY_DATE


def test_reassign_owner_keeps_the_service_name() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.service_name == DEFAULT_SERVICE_NAME


def test_reassign_owner_keeps_the_notes() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.notes == ORIGINAL_NOTES


def test_reassign_owner_keeps_active_lifecycle_status() -> None:
    service = _service_with_alice_and_bob()
    saved = _saved_asset_with_notes(service)

    updated = service.reassign_owner(saved.id, SECOND_OWNER_ID)

    assert updated.status == LIFECYCLE_STATUS_ACTIVE


def test_reassign_owner_allows_the_current_owner() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    updated = service.reassign_owner(saved.id, FIRST_OWNER_ID)

    assert updated.owner_id == FIRST_OWNER_ID


def test_reassign_owner_rejects_a_missing_asset() -> None:
    service = _service_with_alice_and_bob()

    with pytest.raises(AssetNotFoundError, match=str(MISSING_ASSET_ID)):
        service.reassign_owner(MISSING_ASSET_ID, SECOND_OWNER_ID)


def test_reassign_owner_rejects_a_missing_owner() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(OwnerNotFoundError, match=str(MISSING_OWNER_ID)):
        service.reassign_owner(saved.id, MISSING_OWNER_ID)


def test_rejected_reassignment_leaves_the_owner_unchanged() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(OwnerNotFoundError):
        service.reassign_owner(saved.id, MISSING_OWNER_ID)

    assert service.get_asset(saved.id).owner_id == FIRST_OWNER_ID


def test_reassign_owner_leaves_renewal_history_unchanged() -> None:
    assets, owners, saved = _assets_owners_and_saved_asset()
    store = InMemoryRenewalStore(assets)
    renewals = RenewalService(assets, store, FixedClock(TEST_TODAY))
    renewals.renew_asset(_renewal_request(saved.id))
    history_before = store.list_for_asset(saved.id)

    asset_service(assets, owners).reassign_owner(saved.id, SECOND_OWNER_ID)

    assert store.list_for_asset(saved.id) == history_before


def _service_with_alice_and_bob() -> AssetService:
    return asset_service(InMemoryAssetRepository(), _owners_alice_and_bob())


def _assets_owners_and_saved_asset() -> tuple[
    InMemoryAssetRepository, InMemoryOwnerLookup, Asset
]:
    assets = InMemoryAssetRepository()
    owners = _owners_alice_and_bob()
    saved = asset_service(assets, owners).add_asset(valid_new_asset())
    return assets, owners, saved


def _owners_alice_and_bob() -> InMemoryOwnerLookup:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=FIRST_OWNER_ID, name=ALICE_NAME, email=ALICE_EMAIL))
    owners.add(Owner(id=SECOND_OWNER_ID, name=BOB_NAME, email=BOB_EMAIL))
    return owners


def _saved_asset_with_notes(service: AssetService) -> Asset:
    return service.add_asset(valid_new_asset(notes=ORIGINAL_NOTES))


def _renewal_request(asset_id: int) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset_id,
        new_expiry_date=LATER_EXPIRY_DATE,
        note=RENEWAL_NOTE,
    )
