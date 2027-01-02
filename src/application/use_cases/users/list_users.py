from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.users import PaginatedUsersResponse, UserResponse
from application.use_cases._helpers import DEFAULT_PAGE_LIMIT, validate_page
from domain.enums import UserPermission
from domain.services import AuthorizationService


class ListUsersUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, listed_by: UUID, offset: int = 0, limit: int = DEFAULT_PAGE_LIMIT
    ) -> PaginatedUsersResponse:
        validate_page(offset, limit)

        with self.uow_factory() as uow:
            lister_id = uow.user_profiles.get_id(listed_by)
            grants = uow.user_profiles.get_user_grants(lister_id)
            self.authorization_service.require_permission(
                grants, UserPermission.LIST, None
            )
            users, total = uow.user_profiles.list_paginated(offset, limit)

            return PaginatedUsersResponse(
                items=[
                    UserResponse(
                        pid=user.pid,
                        username=user.keycloak_user_id.hex,
                        first_name=user.first_name,
                        last_name=user.last_name,
                        email=user.email,
                        is_enable=user.is_enabled,
                    )
                    for user in users
                ],
                total=total,
                offset=offset,
                limit=limit,
            )
