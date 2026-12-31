from collections.abc import Callable
from uuid import UUID

from application.exceptions import UserProfileNotFound
from application.interfaces import UnitOfWork
from domain.enums import UserPermission
from domain.services import AuthorizationService


class DisableUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, user_pid: UUID, disabled_by: UUID) -> None:
        with self.uow_factory() as uow:
            actor_id = uow.user_profiles.get_id(disabled_by)
            grants = uow.user_profiles.get_user_grants(actor_id)
            self.authorization_service.require_permission(
                grants, UserPermission.DELETE, None
            )

            user = uow.user_profiles.get_by_pid(user_pid)
            if user.id is None:
                raise UserProfileNotFound(f"UserProfile with pid {user_pid} not found.")

            uow.user_profiles.disable(user.id)