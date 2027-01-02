from collections.abc import Callable
from uuid import UUID

from application.exceptions import OrganizationNotFound, OrganizationHasAssociatedUsers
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

            grants = uow.user_profiles.get_user_grants(deleter_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.DELETE, organization.institution_id
            )

            if organization.id is None:
                raise OrganizationNotFound("Organization not found.")

            users = uow.user_profiles.list_by_organization(organization.id)
            if len(users) > 0:
                raise OrganizationHasAssociatedUsers(
                    "Cannot delete organization with associated users."
                )

            child_organizations = uow.organizations.list_by_parent_organization_id(
                organization.id
            )
            if len(child_organizations) > 0:
                raise OrganizationHasAssociatedUsers(
                    "Cannot delete organization with associated child organizations."
                )

            uow.organizations.delete(organization.id)
