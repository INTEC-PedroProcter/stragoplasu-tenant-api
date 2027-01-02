from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses import OrganizationResponse
from application.use_cases._helpers import DEFAULT_PAGE_LIMIT, validate_page
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class ListOrganizationsUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self,
        institution_pid: UUID,
        listed_by: UUID,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_LIMIT,
    ) -> list[OrganizationResponse]:
        with self.uow_factory() as uow:
            lister_id = uow.user_profiles.get_id(listed_by)
            institution = uow.institutions.get_by_pid(institution_pid)

            grants = uow.user_profiles.get_user_grants(lister_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.LIST, institution.id
            )

            validate_page(offset, limit)
            organizations = uow.organizations.list_paginated(offset=offset, limit=limit)

            return [
                OrganizationResponse(
                    pid=organization.pid,
                    name=organization.name,
                    type=organization.type_id,
                    parent_organization_pid=None,  # Assuming parent organization is not included in the response
                    parent_organization=None,  # Assuming parent organization is not included in the response
                    is_enabled=organization.is_enabled,
                    institution=institution.name,
                    institution_pid=institution.pid,
                )
                for organization in organizations[0]
            ]
