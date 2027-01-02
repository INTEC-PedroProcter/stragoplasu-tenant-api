from collections.abc import Callable
from uuid import UUID

from application.commands import CreateOrganizationCommand
from application.exceptions import (
    InstitutionNotFound,
    OrganizationNotFound,
    OrganizationsNotInSameInstitution,
)
from application.interfaces import UnitOfWork
from application.responses import OrganizationResponse
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class CreateOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, command: CreateOrganizationCommand, created_by: UUID
    ) -> OrganizationResponse:
        with self.uow_factory() as uow:
            institution = uow.institutions.get_by_pid(command.institution)
            if institution.id is None:
                raise InstitutionNotFound("Institution not found.")

            creator_id = uow.user_profiles.get_id(created_by)

            grants = uow.user_profiles.get_user_grants(creator_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.CREATE, institution.id
            )

            if command.parent_organization is not None:
                parent_organization = uow.organizations.get_by_pid(
                    command.parent_organization
                )

                if parent_organization.id is None:
                    raise OrganizationNotFound("Parent organization not found.")

                if parent_organization.institution_id != institution.id:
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

            organization = uow.organizations.create(
                command.name,
                command.type,
                institution.id,
                creator_id,
                parent_organization_id,
            )
            return OrganizationResponse(
                pid=organization.pid,
                name=organization.name,
                type=organization.type_id,
                parent_organization=parent_organization_name,
                parent_organization_pid=parent_organization_pid,
                institution=institution.name,
                institution_pid=institution.pid,
                is_enabled=organization.is_enabled,
            )
