import logging
from collections.abc import Callable
from uuid import UUID

from application.commands.users import CreateUserInOrganizationCommand
from application.exceptions import OrganizationNotFound
from application.interfaces import IdentityProvider, UnitOfWork
from domain.enums import UserPermission
from domain.services import AuthorizationService

logger = logging.getLogger(__name__)


class CreateUserInOrganizationUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        identity_provider: IdentityProvider,
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.identity_provider = identity_provider
        self.authorization_service = authorization_service

    def execute(
        self, user: CreateUserInOrganizationCommand, created_by: UUID
    ) -> str:
        with self.uow_factory() as uow:
            creator_id = uow.user_profiles.get_id(created_by)
            grants = uow.user_profiles.get_user_grants(creator_id)

            organization = uow.organizations.get_by_pid(user.organization_pid)
            organization_id = organization.id
            if organization_id is None:
                raise OrganizationNotFound(
                    f"Organization ({user.organization_pid}) not found."
                )

            self.authorization_service.require_permission(
                grants, UserPermission.CREATE, organization.institution_id
            )

        keycloak_user_id = self.identity_provider.create_user(
            user.first_names, user.last_names, user.email, user.password
        )

        try:
            with self.uow_factory() as uow:
                created_user = uow.user_profiles.create(
                    keycloak_user_id,
                    user.first_names,
                    user.last_names,
                    user.email,
                    creator_id,
                )
                created_pid = created_user.pid.hex
                created_user_id = uow.user_profiles.get_id(created_user.pid)
                uow.organizations.add_user_to_organization(
                    created_user_id, organization_id
                )
        except Exception:
            logger.exception("Failed to create local user or organization membership")

            try:
                self.identity_provider.delete_user(keycloak_user_id.hex)
            except Exception as cleanup_exc:
                logger.exception("Failed to delete keycloak user")
                raise RuntimeError(
                    "User creation failed and identity cleanup failed"
                ) from cleanup_exc

            raise

        return created_pid