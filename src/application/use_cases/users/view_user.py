from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.users import UserResponse
from domain.enums import UserPermission
from domain.services import AuthorizationService


class ViewUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, user_pid: UUID, viewed_by: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            viewer_id = uow.user_profiles.get_id(viewed_by)
            grants = uow.user_profiles.get_user_grants(viewer_id)
            self.authorization_service.require_permission(
                grants, UserPermission.VIEW, None
            )
            entity = uow.user_profiles.get_by_pid(user_pid)
            return UserResponse(
                pid=entity.pid,
                username=entity.keycloak_user_id.hex,
                first_name=entity.first_name,
                last_name=entity.last_name,
                email=entity.email,
                is_enable=entity.is_enabled,
            )