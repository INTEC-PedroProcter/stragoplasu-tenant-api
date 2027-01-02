from collections.abc import Callable
from uuid import UUID

from application.exceptions import OrganizationNotFound
from application.interfaces import UnitOfWork
from application.responses import OrganizationResponse
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class ViewOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, organization_pid: UUID, viewed_by: UUID) -> OrganizationResponse:
        with self.uow_factory() as uow:
            viewer_id = uow.user_profiles.get_id(viewed_by)
            organization = uow.organizations.get_by_pid(organization_pid)

            grants = uow.user_profiles.get_user_grants(viewer_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.VIEW, organization.institution_id
            )

            if organization.parent_organization_id is not None:
                parent_organization = uow.organizations.get_by_id(
                    organization.parent_organization_id
                )

                if parent_organization.id is None:
                    raise OrganizationNotFound("Parent organization not found.")

                parent_organization_pid = parent_organization.pid
                parent_organization_name = parent_organization.name
            else:
                parent_organization_pid = None
                parent_organization_name = None

            if organization.id is None:
                raise OrganizationNotFound("Organization not found.")

            institution = uow.institutions.get_by_id(organization.institution_id)

            return OrganizationResponse(
                pid=organization.pid,
                name=organization.name,
                type=organization.type_id,
                parent_organization_pid=parent_organization_pid,
                parent_organization=parent_organization_name,
                is_enabled=organization.is_enabled,
                institution_pid=institution.pid,
                institution=institution.name,
            )
