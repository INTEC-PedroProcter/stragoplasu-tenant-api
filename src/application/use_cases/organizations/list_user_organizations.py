from collections.abc import Callable
from uuid import UUID

from application.exceptions import OrganizationNotFound
from application.interfaces import UnitOfWork
from application.responses import UserResponse, PaginatedOrganizationUsersResponse
from application.use_cases._helpers import validate_page, DEFAULT_PAGE_LIMIT
from domain.enums import OrganizationPermission
from domain.services import AuthorizationService


class ListUserOrganizationsUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self,
        organization_pid: UUID,
        listed_by: UUID,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_LIMIT,
    ) -> PaginatedOrganizationUsersResponse:
        with self.uow_factory() as uow:
            lister_id = uow.user_profiles.get_id(listed_by)
            organization = uow.organizations.get_by_pid(organization_pid)

            grants = uow.user_profiles.get_user_grants(lister_id)
            self.authorization_service.require_permission(
                grants, OrganizationPermission.LIST, organization.institution_id
            )

            if organization.id is None:
                raise OrganizationNotFound("Organization not found.")

            validate_page(offset, limit)

            users, total = uow.user_profiles.list_by_organization_paginated(
                organization.id, offset=offset, limit=limit
            )

            items = [
                UserResponse(
                    pid=user.pid,
                    username=user.keycloak_user_id.hex,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    email=user.email,
                    is_enable=user.is_enabled,
                )
                for user in users
            ]

            return PaginatedOrganizationUsersResponse(
                items=items,
                total=total,
                offset=offset,
                limit=limit,
            )
