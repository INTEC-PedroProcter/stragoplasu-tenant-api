from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.paginated_users_response import PaginatedUsersResponse
from application.responses.user_reponse import UserResponse
from domain.enums import UserPermission
from domain.services import AuthorizationService


class ListUsersUseCase:
    DEFAULT_LIMIT = 50
    MAX_LIMIT = 100

    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, listed_by: UUID, offset: int = 0, limit: int = DEFAULT_LIMIT
    ) -> PaginatedUsersResponse:
        if offset < 0:
            raise ValueError("offset must be non-negative")
        if limit < 1 or limit > self.MAX_LIMIT:
            raise ValueError(f"limit must be between 1 and {self.MAX_LIMIT}")

        with self.uow_factory() as uow:
            lister_id = uow.user_profiles.get_id(listed_by)
            grants = uow.user_profiles.get_user_grants(lister_id)
            self.authorization_service.require_permission(
                grants, UserPermission.LIST, None
            )
            users, total = uow.user_profiles.list_paginated(offset, limit)

            return PaginatedUsersResponse(
                items=[
                    UserResponse(user.pid, user.keycloak_user_id.hex, user.is_enabled)
                    for user in users
                ],
                total=total,
                offset=offset,
                limit=limit,
            )