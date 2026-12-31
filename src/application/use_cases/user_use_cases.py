import logging
from uuid import UUID
from collections.abc import Callable
from domain.enums import UserPermission
from domain.services import AuthorizationService
from application.interfaces import UnitOfWork, IdentityProvider
from application.commands import (
    AssignRoleCommand,
    CreateUserCommand,
    CreateUserInOrganizationCommand,
    RemoveRoleCommand,
)
from application.exceptions import OrganizationNotFound, UserProfileNotFound
from application.responses.paginated_users_response import PaginatedUsersResponse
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
            self.authorization_service.require_permission(
                grants, UserPermission.CREATE, None
            )
            organization = uow.organizations.get_by_pid(user.organization_pid)
            organization_id = organization.id
            if organization_id is None:
                raise OrganizationNotFound(
                    f"Organization ({user.organization_pid}) not found."
                )

        keycloak_user_id = self.identity_provider.create_user(
            user.first_names, user.last_names, user.email, user.password
        )

        try:
            with self.uow_factory() as uow:
                created_user = uow.user_profiles.create(keycloak_user_id, creator_id)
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


class GetUserByKeycloakIDUseCase:
    def __init__(self, uow_factory: Callable[[], UnitOfWork]):
        self.uow_factory = uow_factory

    def execute(self, kid: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            entity = uow.user_profiles.get_by_keycloak_id(kid)

            return UserResponse(
                entity.pid, entity.keycloak_user_id.hex, entity.is_enabled
            )


class ViewUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, user_pid: UUID, viewed_by: UUID) -> UserResponse:
        with self.uow_factory() as uow:
            viewer_id = uow.user_profiles.get_id(viewed_by)
            grants = uow.user_profiles.get_user_grants(viewer_id)
            self.authorization_service.require_permission(
                grants, UserPermission.VIEW, None
            )
            entity = uow.user_profiles.get_by_pid(user_pid)
            return UserResponse(
                entity.pid, entity.keycloak_user_id.hex, entity.is_enabled
            )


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


class AssignRoleToUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, command: AssignRoleCommand, updated_by: UUID) -> None:
        with self.uow_factory() as uow:
            updater_id = uow.user_profiles.get_id(updated_by)
            grants = uow.user_profiles.get_user_grants(updater_id)
            self.authorization_service.require_permission(
                grants, UserPermission.UPDATE, command.institution_id
            )
            user = uow.user_profiles.get_by_pid(command.user_pid)
            if user.id is None:
                raise UserProfileNotFound(
                    f"UserProfile with pid {command.user_pid} not found."
                )

            uow.user_profiles.assign_role(
                user.id, command.role_id, command.institution_id
            )


class RemoveRoleFromUserUseCase:
    def __init__(
        self,
        uow_factory: Callable[[], UnitOfWork],
        authorization_service: AuthorizationService,
    ):
        self.uow_factory = uow_factory
        self.authorization_service = authorization_service

    def execute(self, command: RemoveRoleCommand, updated_by: UUID) -> None:
        with self.uow_factory() as uow:
            updater_id = uow.user_profiles.get_id(updated_by)
            grants = uow.user_profiles.get_user_grants(updater_id)
            self.authorization_service.require_permission(
                grants, UserPermission.UPDATE, command.institution_id
            )
            user = uow.user_profiles.get_by_pid(command.user_pid)
            if user.id is None:
                raise UserProfileNotFound(
                    f"UserProfile with pid {command.user_pid} not found."
                )

            uow.user_profiles.remove_role(
                user.id, command.role_id, command.institution_id
            )
