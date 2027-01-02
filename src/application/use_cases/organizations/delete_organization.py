from collections.abc import Callable
from uuid import UUID

from application.exceptions import OrganizationNotFound
from application.interfaces import UnitOfWork
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class DeleteOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, organization_pid: UUID, deleted_by: UUID) -> None:
        with self.uow_factory() as uow:
            deleter_id = uow.user_profiles.get_id(deleted_by)
            organization = uow.organizations.get_by_pid(organization_pid)
            institution = uow.institutions.get_by_id(organization.institution_id)

            grants = uow.user_profiles.get_user_grants(deleter_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.DELETE, institution.id
            )

            if organization.id is None:
                raise OrganizationNotFound("Organization not found.")

            users = uow.user_profiles.list_by_organization(organization.id)
            if len(users) > 0:
                raise ValueError("Cannot delete organization with associated users.")

            uow.organizations.delete(organization.id)
