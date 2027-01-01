from collections.abc import Callable
from uuid import UUID

from application.commands.institutions import UpdateInstitutionCommand
from application.exceptions import InstitutionNotFound
from application.interfaces import UnitOfWork
from application.responses.institutions import InstitutionResponse
from application.use_cases.institutions._helpers import to_institution_response
from domain.enums import InstitutionPermission
from domain.services import AuthorizationService


class UpdateInstitutionUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(
        self, command: UpdateInstitutionCommand, updated_by: UUID
    ) -> InstitutionResponse:
        with self.uow_factory() as uow:
            actor_id = uow.user_profiles.get_id(updated_by)
            grants = uow.user_profiles.get_user_grants(actor_id)
            institution = uow.institutions.get_by_pid(command.pid)

            if institution.id is None:
                raise InstitutionNotFound()
            
            self.authorization_service.require_permission(
                grants, InstitutionPermission.UPDATE, None
            )
            
            institution.name = command.name
            institution.rnc = command.rnc
            institution.status_id = command.status_id
            institution.updated_by = actor_id
            institution = uow.institutions.update(institution)
            return to_institution_response(institution)