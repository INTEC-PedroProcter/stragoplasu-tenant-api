from collections.abc import Callable
from uuid import UUID

from application.exceptions import InstitutionNotFound
from application.interfaces import UnitOfWork
from application.responses.institutions import PaginatedInstitutionUsersResponse
from application.responses.users import UserResponse
from application.use_cases._helpers import DEFAULT_PAGE_LIMIT, validate_page
from domain.enums import InstitutionPermission
from domain.services import AuthorizationService


class ListInstitutionUsersUseCase:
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
    ) -> PaginatedInstitutionUsersResponse:
        validate_page(offset, limit)
        with self.uow_factory() as uow:
            actor_id = uow.user_profiles.get_id(listed_by)
            grants = uow.user_profiles.get_user_grants(actor_id)
            institution = uow.institutions.get_by_pid(institution_pid)

            if institution.id is None:
                raise InstitutionNotFound()

            self.authorization_service.require_permission(
                grants, InstitutionPermission.LIST, institution.id
            )

            users, total = uow.user_profiles.list_by_institution_paginated(
                institution.id, offset, limit
            )
            return PaginatedInstitutionUsersResponse(
                [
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
                total,
                offset,
                limit,
            )
