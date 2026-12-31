from fastapi import APIRouter, Depends, status
from typing import Annotated, Callable
from domain.services import AuthorizationService
from application.commands import CreateUserCommand
from application.interfaces import IdentityProvider
from application.responses.user_reponse import UserResponse
from application.use_cases import CreateUserUseCase
from presentation.api.dependencies import (
    get_uow_factory,
    get_identity_provider,
    get_current_active_user,
    get_authorization_service,
)

router = APIRouter()


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(
    command: CreateUserCommand,
    identity_provider: Annotated[IdentityProvider, Depends(get_identity_provider)],
    user: Annotated[UserResponse, Depends(get_current_active_user)],
    authorization_service: Annotated[
        AuthorizationService, Depends(get_authorization_service)
    ],
    uow_factory: Callable = Depends(get_uow_factory),
):
    use_case = CreateUserUseCase(uow_factory, identity_provider, authorization_service)
    user_pid = use_case.execute(command, user.pid)

    return {"pid": user_pid}
