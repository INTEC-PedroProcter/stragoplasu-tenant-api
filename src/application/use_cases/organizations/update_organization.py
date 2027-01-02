from collections.abc import Callable
from uuid import UUID

from application.commands import UpdateOrganizationCommand
from application.exceptions import (
    OrganizationNotFound,
    OrganizationsNotInSameInstitution,
    OrganizationCannotBeItsOwnParent
)
from application.interfaces import UnitOfWork
from application.responses import OrganizationResponse
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class UpdateOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, command: UpdateOrganizationCommand, updated_by: UUID
    ) -> OrganizationResponse:
        with self.uow_factory() as uow:
            updater_id = uow.user_profiles.get_id(updated_by)
            organization = uow.organizations.get_by_pid(command.pid)
            institution = uow.institutions.get_by_id(organization.institution_id)

            grants = uow.user_profiles.get_user_grants(updater_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.UPDATE, organization.institution_id
            )

            if command.pid == command.parent_organization:
                raise OrganizationCannotBeItsOwnParent(
                    "Organization cannot be its own parent."
                )

            if command.parent_organization is not None:
                parent_organization = uow.organizations.get_by_pid(
                    command.parent_organization
                )

                if parent_organization.id is None:
                    raise OrganizationNotFound("Parent organization not found.")

                if parent_organization.institution_id != organization.institution_id:
                    raise OrganizationsNotInSameInstitution(
                        "Parent organization does not belong to the same institution."
                    )

                parent_organization_id = parent_organization.id
                parent_organization_pid = parent_organization.pid
                parent_organization_name = parent_organization.name
            else:
                parent_organization_pid = None
                parent_organization_id = None
                parent_organization_name = None

            organization.name = command.name
            organization.type_id = command.type
            organization.parent_organization_id = parent_organization_id
            organization.is_enabled = command.is_enabled

            organization = uow.organizations.update(organization)
            return OrganizationResponse(
                pid=organization.pid,
                name=organization.name,
                type=organization.type_id,
                parent_organization_pid=parent_organization_pid,
                parent_organization=parent_organization_name,
                institution_pid=institution.pid,
                institution=institution.name,
                is_enabled=organization.is_enabled,
            )
