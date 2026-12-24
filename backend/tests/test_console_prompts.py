"""Checks for console id prompts."""

import pytest

from certwatch.console.prompts import read_asset_id, read_owner_id
from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.owner_errors import OwnerValidationError


def test_read_owner_id_returns_a_numeric_id(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "4")

    owner_id = read_owner_id()

    assert owner_id == 4


def test_read_owner_id_rejects_a_non_numeric_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "abc")

    with pytest.raises(OwnerValidationError, match="Owner id"):
        read_owner_id()


def test_read_asset_id_rejects_a_non_numeric_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "xyz")

    with pytest.raises(AssetValidationError, match="Asset id"):
        read_asset_id()
