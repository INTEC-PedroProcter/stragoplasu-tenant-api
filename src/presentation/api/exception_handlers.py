import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from application.exceptions import (
    CatalogItemNotFound,
    CatalogItemSemanticValueNotFound,
    CatalogNotFound,
    CatalogTypeNotFound,
    FileMetadataNotFound,
    IdentityAlreadyExistsError,
    IdentityNotFoundError,
    IdentityProviderError,
    InstitutionNotFound,
    InstitutionStatusNotFound,
    OrganizationNotFound,
    OrganizationTypeNotFound,
    UserOrganizationNotFound,
    UserProfileNotFound,
    RoleNotFound,
    PermissionNotFound
)
from domain.exceptions import PermissionDeniedError

logger = logging.getLogger(__name__)


async def not_found_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc) or "Resource not found."},
    )


async def identity_already_exists_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "An identity with the supplied details already exists."},
    )


async def identity_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc) or "Identity not found."},
    )


async def identity_provider_error_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.warning("Identity provider request failed: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_502_BAD_GATEWAY,
        content={"detail": "The identity provider request failed."},
    )


async def permission_denied_error_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": "The user is missing the permissions required."},
    )


def register_exception_handlers(app: FastAPI) -> None:
    not_found_exceptions = (
        CatalogItemNotFound,
        CatalogItemSemanticValueNotFound,
        CatalogNotFound,
        CatalogTypeNotFound,
        FileMetadataNotFound,
        InstitutionNotFound,
        InstitutionStatusNotFound,
        OrganizationNotFound,
        OrganizationTypeNotFound,
        UserOrganizationNotFound,
        UserProfileNotFound,
        RoleNotFound,
        PermissionNotFound
    )
    for exception_type in not_found_exceptions:
        app.add_exception_handler(exception_type, not_found_exception_handler)

    app.add_exception_handler(
        IdentityAlreadyExistsError, identity_already_exists_handler
    )
    app.add_exception_handler(IdentityNotFoundError, identity_not_found_handler)
    app.add_exception_handler(IdentityProviderError, identity_provider_error_handler)
    app.add_exception_handler(PermissionDeniedError, permission_denied_error_handler)
