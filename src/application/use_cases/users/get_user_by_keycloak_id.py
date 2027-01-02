from collections.abc import Callable
from uuid import UUID

from application.interfaces import UnitOfWork
from application.responses.users import UserResponse


class GetUserByKeycloakIDUseCase:
    def __init__(self, uow_factory: Callable[[], UnitOfWork]):
        self.uow_factory = uow_factory

    def execute(self, kid: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            entity = uow.user_profiles.get_by_keycloak_id(kid)

            return UserResponse(
                pid=entity.pid,
                username=entity.keycloak_user_id.hex,
                first_name=entity.first_name,
                last_name=entity.last_name,
                email=entity.email,
                is_enable=entity.is_enabled,
            )