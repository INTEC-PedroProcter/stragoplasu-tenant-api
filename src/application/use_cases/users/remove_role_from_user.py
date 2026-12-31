from collections.abc import Callable
from uuid import UUID

from application.commands.users import RemoveRoleCommand
from application.exceptions import UserProfileNotFound
from application.interfaces import UnitOfWork
from domain.enums import UserPermission
from domain.services import AuthorizationService


class RemoveRoleFromUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, command: RemoveRoleCommand, updated_by: UUID) -> None:
        with self.uow_factory() as uow:
            updater_id = uow.user_profiles.get_id(updated_by)
            grants = uow.user_profiles.get_user_grants(updater_id)
            self.authorization_service.require_permission(
                grants, UserPermission.UPDATE, command.institution_id
            )
            user = uow.user_profiles.get_by_pid(command.user_pid)
            if user.id is None:
                raise UserProfileNotFound(
                    f"UserProfile with pid {command.user_pid} not found."
                )

            uow.user_profiles.remove_role(
                user.id, command.role_id, command.institution_id
            )