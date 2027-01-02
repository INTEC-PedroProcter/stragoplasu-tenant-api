from collections.abc import Callable
from uuid import UUID

from application.commands import UserToOrganizationCommand
from application.exceptions import InstitutionNotFound, OrganizationNotFound
from application.interfaces import UnitOfWork
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class RemoveUserFromOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, command: UserToOrganizationCommand, updated_by: UUID
    ) -> None:
        with self.uow_factory() as uow:
            updater_id = uow.user_profiles.get_id(updated_by)
            organization = uow.organizations.get_by_pid(command.organization)
            institution = uow.institutions.get_by_id(organization.institution_id)

            grants = uow.user_profiles.get_user_grants(updater_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.REMOVE_USER, institution.id
            )

            user = uow.user_profiles.get_by_pid(command.user)

            if user.id is None:
                raise InstitutionNotFound("User not found.")
            
            if organization.id is None:
                raise OrganizationNotFound("Organization not found.")
            
            uow.organizations.remove_user_from_organization(organization.id, user.id)
