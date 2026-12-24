"""Checks for asset update rules."""

import pytest

from certwatch.domain.asset_errors import AssetNotFoundError, AssetValidationError
from certwatch.domain.asset_values import (
    ASSET_TYPE_API_TOKEN,
    ENVIRONMENT_QA,
    LIFECYCLE_STATUS_ACTIVE,
)
from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.services.asset_service import AssetService
from tests.asset_builders import valid_asset_update, valid_new_asset
from tests.asset_fakes import InMemoryAssetRepository, asset_service, service_with_owner
from tests.owner_fakes import InMemoryOwnerLookup

FIRST_OWNER_ID = 1
SECOND_OWNER_ID = 2
MISSING_ASSET_ID = 9
MISSING_OWNER_ID = 7


def test_update_asset_trims_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(name="  staging.internal TLS  ")
    )

    assert updated.name == "staging.internal TLS"


def test_update_asset_trims_notes() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(notes="  rotate before Friday  ")
    )

    assert updated.notes == "rotate before Friday"


def test_update_asset_keeps_the_same_id() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(saved.id, valid_asset_update())

    assert updated.id == saved.id


def test_update_asset_keeps_active_status() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(saved.id, valid_asset_update())

    assert updated.status == LIFECYCLE_STATUS_ACTIVE


def test_update_asset_can_change_owner() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(owner_id=SECOND_OWNER_ID)
    )

    assert updated.owner_id == SECOND_OWNER_ID


def test_update_asset_refreshes_owner_name_after_reassignment() -> None:
    service = _service_with_alice_and_bob()
    saved = service.add_asset(valid_new_asset())
    service.update_asset(saved.id, valid_asset_update(owner_id=SECOND_OWNER_ID))

    asset = service.get_asset(saved.id)

    assert asset.owner_name == "Bob Security"


def test_update_asset_can_change_expiry_date() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(expiry_date="2027-06-01")
    )

    assert updated.expiry_date == "2027-06-01"


def test_update_asset_can_change_type() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(asset_type=ASSET_TYPE_API_TOKEN)
    )

    assert updated.asset_type == ASSET_TYPE_API_TOKEN


def test_update_asset_can_change_environment() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    updated = service.update_asset(
        saved.id, valid_asset_update(environment=ENVIRONMENT_QA)
    )

    assert updated.environment == ENVIRONMENT_QA


def test_update_asset_rejects_missing_asset() -> None:
    service = service_with_owner()

    with pytest.raises(AssetNotFoundError, match=str(MISSING_ASSET_ID)):
        service.update_asset(MISSING_ASSET_ID, valid_asset_update())


def test_update_asset_rejects_missing_owner() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(OwnerNotFoundError, match=str(MISSING_OWNER_ID)):
        service.update_asset(
            saved.id, valid_asset_update(owner_id=MISSING_OWNER_ID)
        )


def test_update_asset_rejects_empty_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(AssetValidationError, match="Asset name"):
        service.update_asset(saved.id, valid_asset_update(name="   "))


def test_update_asset_rejects_unknown_asset_type() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(AssetValidationError, match="Asset type"):
        service.update_asset(saved.id, valid_asset_update(asset_type="password"))


def test_update_asset_rejects_invalid_expiry_date() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    with pytest.raises(AssetValidationError, match="Expiry date"):
        service.update_asset(
            saved.id, valid_asset_update(expiry_date="15-01-2027")
        )


def _service_with_alice_and_bob() -> AssetService:
    owners = InMemoryOwnerLookup()
    owners.add(
        Owner(id=FIRST_OWNER_ID, name="Alice Platform", email="alice@example.com")
    )
    owners.add(
        Owner(id=SECOND_OWNER_ID, name="Bob Security", email="bob@example.com")
    )
    return asset_service(InMemoryAssetRepository(), owners)
