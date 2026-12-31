from collections.abc import Callable
from uuid import UUID

from application.commands.institutions import CreateInstitutionCommand
from application.interfaces import UnitOfWork
from application.responses.institutions import InstitutionResponse
from application.use_cases.institutions._helpers import to_institution_response
from domain.enums import InstitutionPermission
from domain.services import AuthorizationService


class CreateInstitutionUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, command: CreateInstitutionCommand, created_by: UUID
    ) -> InstitutionResponse:
        with self.uow_factory() as uow:
            creator_id = uow.user_profiles.get_id(created_by)
            grants = uow.user_profiles.get_user_grants(creator_id)
            self.authorization_service.require_permission(
                grants, InstitutionPermission.CREATE, None
            )
            institution = uow.institutions.create(
                command.name, command.rnc, command.status_id, creator_id
            )
            return to_institution_response(institution)