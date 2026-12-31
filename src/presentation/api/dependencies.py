import httpx
from uuid import UUID
from typing import Annotated, Callable
from jwt import InvalidTokenError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from domain.services import AuthorizationService
from application.responses.user_reponse import UserResponse
from application.use_cases import GetUserByKeycloakIDUseCase
from infrastructure.databases.sqlalchemy import SessionLocal
from infrastructure.identity.token_provider import TokenProvider
from infrastructure.persistence.sqlalchemy import SQLAlchemyUnitOfWork
from infrastructure.identity.keycloak import KeycloakIdentityProvider
from infrastructure.identity.keycloak import KeycloakTokenProvider
from infrastructure.storage.filesystem import FilesystemStorageProvider
from infrastructure.config import env
from presentation.helpers import decode_jwt_token

http_client = httpx.Client()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=env.KEYCLOAK_TOKEN_URL)


def get_uow_factory():
    return lambda: SQLAlchemyUnitOfWork(SessionLocal)


def get_token_provider():
    return KeycloakTokenProvider(
        http_client,
        env.KEYCLOAK_URL,
        env.KEYCLOAK_REALM,
        env.KEYCLOAK_CLIENT_ID,
        env.KEYCLOAK_CLIENT_SECRET,
    )


def get_identity_provider(
    token_provider: Annotated[TokenProvider, Depends(get_token_provider)],
):
    return KeycloakIdentityProvider(
        http_client, token_provider, env.KEYCLOAK_URL, env.KEYCLOAK_REALM
    )


def get_storage_provider():
    return FilesystemStorageProvider(env.BASE_DIR, env.STORAGE_ROOT)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    uow_factory: Callable = Depends(get_uow_factory),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_jwt_token(token)
        sub = payload.get("sub")

        if sub is None:
            raise credentials_exception

        sub = UUID(sub)
    except InvalidTokenError, ValueError:
        raise credentials_exception

    use_case = GetUserByKeycloakIDUseCase(uow_factory)
    user = use_case.execute(sub)
    if user is None:
        raise credentials_exception

    return user


def get_current_active_user(
    current_user: Annotated[UserResponse, Depends(get_current_user)],
):
    if not current_user.is_enable:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def get_authorization_service():
    return AuthorizationService()
