from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.institutions import PaginatedInstitutionsResponse
from application.use_cases._helpers import DEFAULT_PAGE_LIMIT, validate_page
from application.use_cases.institutions._helpers import to_institution_response
from domain.enums import InstitutionPermission
from domain.services import AuthorizationService


class ListInstitutionsUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, listed_by: UUID, offset: int = 0, limit: int = DEFAULT_PAGE_LIMIT
    ) -> PaginatedInstitutionsResponse:
        validate_page(offset, limit)
        with self.uow_factory() as uow:
            actor_id = uow.user_profiles.get_id(listed_by)
            grants = uow.user_profiles.get_user_grants(actor_id)
            self.authorization_service.require_permission(
                grants, InstitutionPermission.LIST, None
            )
            institutions, total = uow.institutions.list_paginated(offset, limit)
            return PaginatedInstitutionsResponse(
                [to_institution_response(item) for item in institutions],
                total,
                offset,
                limit,
            )
