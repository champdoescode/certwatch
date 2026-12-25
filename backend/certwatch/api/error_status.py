"""Map CertWatch errors to HTTP status codes."""

from http import HTTPStatus

from certwatch.db.connection import DatabaseConnectionError
from certwatch.db.session import ForeignKeyConstraintError, UniqueConstraintError
from certwatch.domain.asset_errors import AssetNotFoundError, AssetValidationError
from certwatch.domain.owner_errors import (
    DuplicateOwnerEmailError,
    OwnerNotFoundError,
    OwnerValidationError,
)
from certwatch.domain.renewal_errors import RenewalValidationError
from certwatch.errors import CertWatchError

ERROR_STATUS_BY_TYPE = (
    (OwnerNotFoundError, HTTPStatus.NOT_FOUND),
    (AssetNotFoundError, HTTPStatus.NOT_FOUND),
    (DuplicateOwnerEmailError, HTTPStatus.CONFLICT),
    (OwnerValidationError, HTTPStatus.BAD_REQUEST),
    (AssetValidationError, HTTPStatus.BAD_REQUEST),
    (RenewalValidationError, HTTPStatus.BAD_REQUEST),
    (UniqueConstraintError, HTTPStatus.CONFLICT),
    (ForeignKeyConstraintError, HTTPStatus.CONFLICT),
    (DatabaseConnectionError, HTTPStatus.SERVICE_UNAVAILABLE),
)


def status_code_for(error: CertWatchError) -> int:
    for error_type, status_code in ERROR_STATUS_BY_TYPE:
        if isinstance(error, error_type):
            return int(status_code)
    return int(HTTPStatus.INTERNAL_SERVER_ERROR)
