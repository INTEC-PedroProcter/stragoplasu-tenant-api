import unittest
from contextlib import AbstractContextManager
from uuid import UUID, uuid4

from application.commands.users import (
    AssignRoleCommand,
    CreateUserCommand,
    CreateUserInOrganizationCommand,
    RemoveRoleCommand,
)
from application.use_cases import (
    AssignRoleToUserUseCase,
    CreateUserUseCase,
    CreateUserInOrganizationUseCase,
    DisableUserUseCase,
    ListUsersUseCase,
    RemoveRoleFromUserUseCase,
    ViewUserUseCase,
)
from domain.entities import Organization, ScopedPermission, UserGrant, UserProfile
from domain.services import AuthorizationService


class FakeIdentityProvider:
    def __init__(self) -> None:
        self.user_id = uuid4()
        self.deleted_user_ids: list[str] = []

    def create_user(self, first_name: str, last_name: str, email: str, password: str):
        return self.user_id

    def delete_user(self, user_id: str) -> None:
        self.deleted_user_ids.append(user_id)


class FakeUserProfileRepository:
    def __init__(self, grants: UserGrant, profiles_by_pid: dict[UUID, UserProfile]):
        self.grants = grants
        self.profiles_by_pid = profiles_by_pid
        self.assigned_roles: list[tuple[int, int, int | None]] = []
        self.removed_roles: list[tuple[int, int, int | None]] = []
        self.disabled_user_ids: list[int] = []
        self.created_keycloak_id: UUID | None = None
        self.created_profile_details: tuple[str, str, str] | None = None

    def get_id(self, pid: UUID) -> int:
        profile = self.profiles_by_pid.get(pid)
        if profile is not None and profile.id is not None:
            return profile.id
        raise AssertionError(f"No user profile for PID {pid}")

    def get_user_grants(self, user_id: int) -> UserGrant:
        return self.grants

    def create(
        self,
        keycloak_user_id: UUID,
        first_name: str,
        last_name: str,
        email: str,
        created_by: int,
    ) -> UserProfile:
        self.created_keycloak_id = keycloak_user_id
        self.created_profile_details = (first_name, last_name, email)
        created_profile = UserProfile(
            id=30,
            pid=UUID("12345678-1234-5678-1234-567812345678"),
            keycloak_user_id=keycloak_user_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            created_by=created_by,
        )
        self.profiles_by_pid[created_profile.pid] = created_profile
        return created_profile

    def get_by_pid(self, pid: UUID) -> UserProfile:
        return self.profiles_by_pid[pid]

    def disable(self, user_id: int) -> None:
        self.disabled_user_ids.append(user_id)

    def list_paginated(self, offset: int, limit: int) -> tuple[list[UserProfile], int]:
        profiles = sorted(self.profiles_by_pid.values(), key=lambda profile: profile.id or 0)
        return profiles[offset : offset + limit], len(profiles)

    def assign_role(self, user_id: int, role_id: int, institution_id: int | None):
        self.assigned_roles.append((user_id, role_id, institution_id))

    def remove_role(self, user_id: int, role_id: int, institution_id: int | None):
        self.removed_roles.append((user_id, role_id, institution_id))


class FakeOrganizationRepository:
    def __init__(self, organization: Organization):
        self.organization = organization
        self.memberships: list[tuple[int, int]] = []

    def get_by_pid(self, pid: UUID) -> Organization:
        return self.organization

    def add_user_to_organization(self, user_id: int, organization_id: int) -> None:
        self.memberships.append((user_id, organization_id))


class FakeUnitOfWork(AbstractContextManager):
    def __init__(self, user_profiles, organizations=None):
        self.user_profiles = user_profiles
        self.organizations = organizations

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        return False


class UserUseCaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.actor_pid = uuid4()
        self.actor = UserProfile(id=10, pid=self.actor_pid)
        self.profiles = {self.actor_pid: self.actor}

    def test_create_user_adds_profile_to_requested_organization(self) -> None:
        organization_pid = uuid4()
        organization = Organization(
            id=20,
            pid=organization_pid,
            type_id=1,
            institution_id=4,
            name="Example",
            created_by=10,
        )
        repository = FakeUserProfileRepository(
            UserGrant(self.actor, (ScopedPermission("user:create", None),)),
            self.profiles,
        )
        organizations = FakeOrganizationRepository(organization)
        identity_provider = FakeIdentityProvider()
        use_case = CreateUserInOrganizationUseCase(
            lambda: FakeUnitOfWork(repository, organizations),
            identity_provider,
            AuthorizationService(),
        )

        result = use_case.execute(
            CreateUserInOrganizationCommand(
                "Ada", "Lovelace", "ada@example.test", "password", organization_pid
            ),
            self.actor_pid,
        )

        self.assertEqual(result, "12345678123456781234567812345678")
        self.assertEqual(repository.created_keycloak_id, identity_provider.user_id)
        self.assertEqual(
            repository.created_profile_details,
            ("Ada", "Lovelace", "ada@example.test"),
        )
        self.assertEqual(organizations.memberships, [(30, 20)])
        self.assertEqual(identity_provider.deleted_user_ids, [])

    def test_assign_and_remove_role_for_user_at_institution_scope(self) -> None:
        target_pid = uuid4()
        self.profiles[target_pid] = UserProfile(id=30, pid=target_pid)
        repository = FakeUserProfileRepository(
            UserGrant(self.actor, (ScopedPermission("user:update", 4),)),
            self.profiles,
        )
        uow_factory = lambda: FakeUnitOfWork(repository)
        authorization_service = AuthorizationService()

        AssignRoleToUserUseCase(uow_factory, authorization_service).execute(
            AssignRoleCommand(target_pid, role_id=7, institution_id=4),
            self.actor_pid,
        )
        RemoveRoleFromUserUseCase(uow_factory, authorization_service).execute(
            RemoveRoleCommand(target_pid, role_id=7, institution_id=4),
            self.actor_pid,
        )

        self.assertEqual(repository.assigned_roles, [(30, 7, 4)])
        self.assertEqual(repository.removed_roles, [(30, 7, 4)])

    def test_view_user_requires_view_permission_and_returns_user(self) -> None:
        target_pid = uuid4()
        target = UserProfile(
            id=30,
            pid=target_pid,
            keycloak_user_id=uuid4(),
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.test",
        )
        self.profiles[target_pid] = target
        repository = FakeUserProfileRepository(
            UserGrant(self.actor, (ScopedPermission("user:view", None),)),
            self.profiles,
        )

        response = ViewUserUseCase(
            lambda: FakeUnitOfWork(repository), AuthorizationService()
        ).execute(target_pid, self.actor_pid)

        self.assertEqual(response.pid, target_pid)
        self.assertEqual(response.username, target.keycloak_user_id.hex)
        self.assertEqual(response.first_name, "Ada")
        self.assertEqual(response.last_name, "Lovelace")
        self.assertEqual(response.email, "ada@example.test")
        self.assertTrue(response.is_enable)

    def test_list_users_returns_requested_page_and_total(self) -> None:
        profiles = [
            UserProfile(id=user_id, pid=uuid4(), keycloak_user_id=uuid4())
            for user_id in (10, 20, 30, 40)
        ]
        for profile in profiles:
            self.profiles[profile.pid] = profile
        repository = FakeUserProfileRepository(
            UserGrant(self.actor, (ScopedPermission("user:list", None),)),
            self.profiles,
        )

        response = ListUsersUseCase(
            lambda: FakeUnitOfWork(repository), AuthorizationService()
        ).execute(self.actor_pid, offset=1, limit=2)

        self.assertEqual([item.pid for item in response.items], [profiles[0].pid, profiles[1].pid])
        self.assertEqual(response.total, 5)
        self.assertEqual(response.offset, 1)
        self.assertEqual(response.limit, 2)

    def test_disable_user_requires_delete_permission_and_disables_profile(self) -> None:
        target_pid = uuid4()
        self.profiles[target_pid] = UserProfile(id=30, pid=target_pid)
        repository = FakeUserProfileRepository(
            UserGrant(self.actor, (ScopedPermission("user:delete", None),)),
            self.profiles,
        )

        DisableUserUseCase(
            lambda: FakeUnitOfWork(repository), AuthorizationService()
        ).execute(target_pid, self.actor_pid)

        self.assertEqual(repository.disabled_user_ids, [30])


if __name__ == "__main__":
    unittest.main()