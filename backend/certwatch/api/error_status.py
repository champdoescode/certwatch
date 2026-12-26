"""Map CertWatch errors to HTTP status codes."""

from http import HTTPStatus

from certwatch.db.connection import DatabaseConnectionError
from certwatch.db.session import ForeignKeyConstraintError, UniqueConstraintError
from certwatch.domain.account_errors import (
    AccessTokenNotFoundError,
    AccountNotFoundError,
    DuplicateAccountEmailError,
)
from certwatch.domain.asset_errors import AssetNotFoundError, AssetValidationError
from certwatch.domain.auth_errors import (
    AccessDeniedError,
    AccountValidationError,
    EmployeeLoginUnavailableError,
    InactiveAccountError,
    InvalidCredentialsError,
    LoginRequiredError,
    TokenExpiredError,
)
from certwatch.domain.owner_errors import (
    DuplicateOwnerEmailError,
    OwnerNotFoundError,
    OwnerValidationError,
)
from certwatch.domain.project_errors import (
    DuplicateProjectNameError,
    ProjectNotFoundError,
    ProjectValidationError,
)
from certwatch.domain.renewal_errors import RenewalValidationError
from certwatch.errors import CertWatchError

ERROR_STATUS_BY_TYPE = (
    (OwnerNotFoundError, HTTPStatus.NOT_FOUND),
    (AssetNotFoundError, HTTPStatus.NOT_FOUND),
    (ProjectNotFoundError, HTTPStatus.NOT_FOUND),
    (AccountNotFoundError, HTTPStatus.NOT_FOUND),
    (DuplicateOwnerEmailError, HTTPStatus.CONFLICT),
    (DuplicateProjectNameError, HTTPStatus.CONFLICT),
    (DuplicateAccountEmailError, HTTPStatus.CONFLICT),
    (OwnerValidationError, HTTPStatus.BAD_REQUEST),
    (AssetValidationError, HTTPStatus.BAD_REQUEST),
    (ProjectValidationError, HTTPStatus.BAD_REQUEST),
    (AccountValidationError, HTTPStatus.BAD_REQUEST),
    (RenewalValidationError, HTTPStatus.BAD_REQUEST),
    (InvalidCredentialsError, HTTPStatus.UNAUTHORIZED),
    (LoginRequiredError, HTTPStatus.UNAUTHORIZED),
    (TokenExpiredError, HTTPStatus.UNAUTHORIZED),
    (AccessTokenNotFoundError, HTTPStatus.UNAUTHORIZED),
    (InactiveAccountError, HTTPStatus.UNAUTHORIZED),
    (EmployeeLoginUnavailableError, HTTPStatus.FORBIDDEN),
    (AccessDeniedError, HTTPStatus.FORBIDDEN),
    (UniqueConstraintError, HTTPStatus.CONFLICT),
    (ForeignKeyConstraintError, HTTPStatus.CONFLICT),
    (DatabaseConnectionError, HTTPStatus.SERVICE_UNAVAILABLE),
)


def status_code_for(error: CertWatchError) -> int:
    for error_type, status_code in ERROR_STATUS_BY_TYPE:
        if isinstance(error, error_type):
            return int(status_code)
    return int(HTTPStatus.INTERNAL_SERVER_ERROR)
