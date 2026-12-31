import unittest
from contextlib import AbstractContextManager
from collections.abc import Callable
from typing import cast
from uuid import uuid4

from application.commands.institutions import (
    CreateInstitutionCommand,
    UpdateInstitutionCommand,
)
from application.use_cases.institutions import (
    CreateInstitutionUseCase,
    DisableInstitutionUseCase,
    EnableInstitutionUseCase,
    ListInstitutionUsersUseCase,
    ListInstitutionsUseCase,
    UpdateInstitutionUseCase,
    ViewInstitutionUseCase,
)
from domain.entities import Institution, InstitutionStatus, ScopedPermission, UserGrant, UserProfile
from domain.services import AuthorizationService
from application.interfaces import UnitOfWork


class FakeUserRepository:
    def __init__(self, actor: UserProfile):
        self.actor = actor
        self.users = [
            UserProfile(id=81, pid=uuid4(), keycloak_user_id=uuid4()),
            UserProfile(id=82, pid=uuid4(), keycloak_user_id=uuid4()),
        ]
        self.institution_user_query: tuple[int, int, int] | None = None

    def get_id(self, pid):
        return self.actor.id

    def get_user_grants(self, user_id):
        permissions = tuple(
            ScopedPermission(permission, None)
            for permission in (
                "institution:create",
                "institution:list",
                "institution:view",
                "institution:update",
            )
        )
        return UserGrant(self.actor, permissions)

    def list_by_institution_paginated(self, institution_id, offset, limit):
        self.institution_user_query = (institution_id, offset, limit)
        return self.users[offset : offset + limit], len(self.users)


class FakeInstitutionRepository:
    def __init__(self):
        self.institution = Institution(
            id=44,
            pid=uuid4(),
            name="Example Institution",
            rnc="12345678901",
            status_id=5,
            created_by=10,
        )
        self.institutions = [self.institution]
        self.statuses = {
            "Active": InstitutionStatus(1, "Active", None),
            "Inactive": InstitutionStatus(2, "Inactive", None),
        }
        self.status_updates: list[tuple[int, int, int]] = []
        self.create_args = None

    def create(self, name, rnc, status_id, created_by):
        self.create_args = (name, rnc, status_id, created_by)
        self.institution = Institution(
            id=44,
            pid=uuid4(),
            name=name,
            rnc=rnc,
            status_id=status_id,
            created_by=created_by,
        )
        return self.institution

    def list_paginated(self, offset, limit):
        return self.institutions[offset : offset + limit], len(self.institutions)

    def get_by_pid(self, pid):
        if pid != self.institution.pid:
            raise AssertionError("unexpected institution PID")
        return self.institution

    def update(self, institution):
        self.institution = institution
        return institution

    def get_status_by_name(self, name):
        return self.statuses[name]

    def update_status(self, institution_id, status_id, updated_by):
        self.status_updates.append((institution_id, status_id, updated_by))
        self.institution.status_id = status_id
        self.institution.updated_by = updated_by
        return self.institution


class FakeUnitOfWork(AbstractContextManager):
    def __init__(self, user_profiles, institutions):
        self.user_profiles = user_profiles
        self.institutions = institutions

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class InstitutionUseCaseTests(unittest.TestCase):
    def setUp(self):
        self.actor = UserProfile(id=10, pid=uuid4())
        self.users = FakeUserRepository(self.actor)
        self.institutions = FakeInstitutionRepository()
        self.uow_factory = cast(
            Callable[[], UnitOfWork],
            lambda: FakeUnitOfWork(self.users, self.institutions),
        )
        self.authorization = AuthorizationService()

    def test_create_list_view_and_update_institution(self):
        created = CreateInstitutionUseCase(
            self.uow_factory, self.authorization
        ).execute(CreateInstitutionCommand("New Institution", "10101010101", 5), self.actor.pid)
        self.assertEqual(self.institutions.create_args, ("New Institution", "10101010101", 5, 10))
        self.assertEqual(created.name, "New Institution")

        page = ListInstitutionsUseCase(
            self.uow_factory, self.authorization
        ).execute(self.actor.pid, offset=0, limit=1)
        self.assertEqual(page.total, 1)
        self.assertEqual(len(page.items), 1)

        viewed = ViewInstitutionUseCase(
            self.uow_factory, self.authorization
        ).execute(self.institutions.institution.pid, self.actor.pid)
        self.assertEqual(viewed.pid, self.institutions.institution.pid)

        updated = UpdateInstitutionUseCase(
            self.uow_factory, self.authorization
        ).execute(
            UpdateInstitutionCommand(
                self.institutions.institution.pid, "Renamed", "11111111111", 5
            ),
            self.actor.pid,
        )
        self.assertEqual(updated.name, "Renamed")
        self.assertEqual(self.institutions.institution.updated_by, self.actor.id)

    def test_enable_disable_institution_use_named_statuses(self):
        institution_pid = self.institutions.institution.pid
        disabled = DisableInstitutionUseCase(
            self.uow_factory, self.authorization
        ).execute(institution_pid, self.actor.pid)
        enabled = EnableInstitutionUseCase(
            self.uow_factory, self.authorization
        ).execute(institution_pid, self.actor.pid)

        self.assertEqual(disabled.status_id, self.institutions.statuses["Inactive"].id)
        self.assertEqual(enabled.status_id, self.institutions.statuses["Active"].id)
        self.assertEqual(self.institutions.status_updates, [(44, 2, 10), (44, 1, 10)])

    def test_list_users_in_institution_is_paginated(self):
        page = ListInstitutionUsersUseCase(
            self.uow_factory, self.authorization
        ).execute(self.institutions.institution.pid, self.actor.pid, offset=1, limit=1)

        self.assertEqual(page.total, 2)
        self.assertEqual(len(page.items), 1)
        self.assertEqual(self.users.institution_user_query, (44, 1, 1))


if __name__ == "__main__":
    unittest.main()
