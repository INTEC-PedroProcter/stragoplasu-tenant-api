from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.user_reponse import UserResponse


class GetUserByKeycloakIDUseCase:
    def __init__(self, uow_factory: Callable[[], UnitOfWork]):
        self.uow_factory = uow_factory

    def execute(self, kid: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            entity = uow.user_profiles.get_by_keycloak_id(kid)

            return UserResponse(
                entity.pid, entity.keycloak_user_id.hex, entity.is_enabled
            )