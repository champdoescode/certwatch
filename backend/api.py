"""Start the CertWatch HTTP API."""

import uvicorn

from certwatch.api.app import create_app
from certwatch.config import load_settings
from certwatch.db.schema import initialize_schema
from certwatch.errors import CertWatchError
from certwatch.service_wiring import build_services

API_HOST = "127.0.0.1"
API_PORT = 8000
ERROR_PREFIX = "Error: "


def start_api() -> None:
    initialize_schema(load_settings())
    uvicorn.run(
        create_app(build_services()),
        host=API_HOST,
        port=API_PORT,
    )


if __name__ == "__main__":
    try:
        start_api()
    except CertWatchError as error:
        print(f"{ERROR_PREFIX}{error}")
