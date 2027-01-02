from collections.abc import Callable
from uuid import UUID

from application.exceptions.institution import InstitutionNotFound
from application.interfaces import UnitOfWork
from application.responses import OrganizationResponse, PaginatedOrganizationsResponse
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
    ) -> PaginatedOrganizationsResponse:
        with self.uow_factory() as uow:
            lister_id = uow.user_profiles.get_id(listed_by)
            institution = uow.institutions.get_by_pid(institution_pid)

            grants = uow.user_profiles.get_user_grants(lister_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.LIST, institution.id
            )

            if institution.id is None:
                raise InstitutionNotFound(f"Institution ({institution_pid}) not found.")

            validate_page(offset, limit)
            organizations, total = uow.organizations.list_by_institution_paginated(
                institution.id, offset=offset, limit=limit
            )

            items = []
            for org in organizations:
                parent_organization_pid = None
                parent_organization_name = None
                if org.parent_organization_id is not None:
                    parent_organization = uow.organizations.get_by_id(
                        org.parent_organization_id
                    )

                    parent_organization_pid = parent_organization.pid
                    parent_organization_name = parent_organization.name

                if org.parent_organization_id is not None:
                    parent_org = uow.organizations.get_by_id(org.parent_organization_id)
                    if parent_org.id is not None:
                        parent_organization_pid = parent_org.pid
                        parent_organization_name = parent_org.name

                items.append(
                    OrganizationResponse(
                        pid=org.pid,
                        name=org.name,
                        type=org.type_id,
                        parent_organization_pid=parent_organization_pid,
                        parent_organization=parent_organization_name,
                        institution_pid=institution.pid,
                        institution=institution.name,
                        is_enabled=org.is_enabled,
                    )
                )

            return PaginatedOrganizationsResponse(
                items=items, total=total, offset=offset, limit=limit
            )
