import logging
from uuid import UUID
from collections.abc import Callable
from domain.enums import UserPermission
from domain.services import AuthorizationService
from application.interfaces import UnitOfWork, IdentityProvider
from application.commands import CreateUserCommand
from application.responses.user_reponse import UserResponse

logger = logging.getLogger(__name__)


class CreateUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        identity_provider: IdentityProvider,
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.identity_provider = identity_provider
        self.authorization_service = authorization_service

    def execute(self, user: CreateUserCommand, created_by: UUID) -> str:
        with self.uow_factory() as uow:
            creator_id = uow.user_profiles.get_id(created_by)
            grants = uow.user_profiles.get_user_grants(creator_id)
            self.authorization_service.require_permission(
                grants, UserPermission.CREATE, None
            )

        user_id = self.identity_provider.create_user(
            user.first_names, user.last_names, user.email, user.password
        )

        try:
            with self.uow_factory() as uow:
                created_user = uow.user_profiles.create(user_id, creator_id)
                created_pid = created_user.pid.hex
        except Exception:
            logger.exception("Failed to create local user profile")

            try:
                self.identity_provider.delete_user(user_id.hex)
            except Exception as cleanup_exc:
                logger.exception("Failed to delete keycloak user")
                raise RuntimeError(
                    "User creation failed and identity cleanup failed"
                ) from cleanup_exc

            raise

        return created_pid


class GetUserByKeycloakIDUseCase:
    def __init__(self, uow_factory: Callable[[], UnitOfWork]):
        self.uow_factory = uow_factory

    def execute(self, kid: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            entity = uow.user_profiles.get_by_keycloak_id(kid)

            return UserResponse(
                entity.pid, entity.keycloak_user_id.hex, entity.is_enabled
            )
