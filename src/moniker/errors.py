"""HTTP error handling for the Moniker API.

Translate application-layer exceptions into HTTP responses
and describe common error responses exposed by API routes.

This module is responsible for:

mapping catalogue exceptions to HTTP status codes
defining reusable API error response descriptions

It does not:

implement catalogue behaviour
access persistence stores
manage database transactions

"""

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from moniker.catalogue import (
    InvalidNameTransitionError,
    NameAlreadyExistsError,
    NameNotFoundError,
    SourceAlreadyExistsError,
)
from moniker.stores import MonikerReadWriteError

type ResponseDescriptions = dict[
    int | str,
    dict[str, Any],
]


class ErrorResponse(BaseModel):
    """A standard error returned by the Moniker API."""

    detail: str


SOURCE_NOT_FOUND_RESPONSE: ResponseDescriptions = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "The requested source does not exist.",
    },
}

SOURCE_CREATE_RESPONSES: ResponseDescriptions = {
    status.HTTP_409_CONFLICT: {
        "model": ErrorResponse,
        "description": "A source with this title and type already exists.",
    },
}

NAME_NOT_FOUND_RESPONSE: ResponseDescriptions = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "The requested name does not exist.",
    },
}

NAME_CREATE_RESPONSES: ResponseDescriptions = {
    status.HTTP_409_CONFLICT: {
        "model": ErrorResponse,
        "description": "The requested name already exists or is reserved.",
    },
}

NAME_TRANSITION_RESPONSES: ResponseDescriptions = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "The requested name does not exist.",
    },
    status.HTTP_409_CONFLICT: {
        "model": ErrorResponse,
        "description": "The requested lifecycle transition is invalid.",
    },
}

SUGGESTION_NOT_FOUND_RESPONSE: ResponseDescriptions = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "No available name matches the supplied filters.",
    },
}


def register_exception_handlers(app: FastAPI) -> None:
    """Register application exception handlers with FastAPI."""

    @app.exception_handler(SourceAlreadyExistsError)
    async def source_already_exists(
        request: Request,
        error: SourceAlreadyExistsError,
    ) -> JSONResponse:
        """Return a conflict when a source already exists."""
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": str(error),
            },
        )

    @app.exception_handler(NameAlreadyExistsError)
    async def name_already_exists(
        request: Request,
        error: NameAlreadyExistsError,
    ) -> JSONResponse:
        """Return a conflict when a name already exists."""
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": str(error),
            },
        )

    @app.exception_handler(NameNotFoundError)
    async def name_not_found(
        request: Request,
        error: NameNotFoundError,
    ) -> JSONResponse:
        """Return not found for an unknown name."""
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "detail": str(error),
            },
        )

    @app.exception_handler(InvalidNameTransitionError)
    async def invalid_name_transition(
        request: Request,
        error: InvalidNameTransitionError,
    ) -> JSONResponse:
        """Return conflict for an invalid transition."""
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": str(error),
            },
        )

    @app.exception_handler(MonikerReadWriteError)
    async def moniker_read_write_error(
        request: Request,
        error: MonikerReadWriteError,
    ) -> JSONResponse:
        """Return internal server error for a read/write failure."""
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": str(error),
            },
        )
