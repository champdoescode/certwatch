"""Turn CertWatch errors into JSON HTTP responses."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from certwatch.api.api_messages import ERROR_DETAIL_KEY
from certwatch.api.error_status import status_code_for
from certwatch.errors import CertWatchError


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(CertWatchError, handle_certwatch_error)


def handle_certwatch_error(
    request: Request, error: CertWatchError
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code_for(error),
        content={ERROR_DETAIL_KEY: str(error)},
    )
