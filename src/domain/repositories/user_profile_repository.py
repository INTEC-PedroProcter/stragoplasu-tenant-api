from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from domain.entities import UserProfile, UserGrant


class UserProfileRepository(ABC):
    @abstractmethod
    def list(self) -> List[UserProfile]:
        pass

    @abstractmethod
    def list_paginated(self, offset: int, limit: int) -> tuple[List[UserProfile], int]:
        """Return a page of users and the total number of matching users."""

    @abstractmethod
    def list_by_institution_paginated(
        self, institution_id: int, offset: int, limit: int
    ) -> tuple[List[UserProfile], int]:
        """List distinct user profiles linked through organizations in an institution."""
        pass

    @abstractmethod
    def list_by_institution_paginated(
        self, institution_id: int, offset: int, limit: int
    ) -> tuple[List[UserProfile], int]:
        """List distinct user profiles linked through organizations in an institution."""
        pass

    @abstractmethod
    def list_by_organization(self, organization_id: int) -> List[UserProfile]:
        pass

    @abstractmethod
    def list_by_organization_paginated(
        self, organization_id: int, offset: int, limit: int
    ) -> tuple[List[UserProfile], int]:
        """List distinct user profiles linked through an organization."""
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> UserProfile:
        pass

    @abstractmethod
    def get_by_pid(self, pid: UUID) -> UserProfile:
        pass

    @abstractmethod
    def get_by_keycloak_id(self, kid: UUID) -> UserProfile:
        pass

    @abstractmethod
    def create(
        self,
        user_id: UUID,
        first_name: str,
        last_name: str,
        email: str,
        created_by: int | None,
    ) -> UserProfile:
        pass

    @abstractmethod
    def update(self, user_profile: UserProfile) -> UserProfile:
        pass

    @abstractmethod
    def disable(self, user_profile_id: int) -> None:
        pass

    @abstractmethod
    def delete(self, user_profile_id: int) -> None:
        pass

    @abstractmethod
    def assign_role(
        self, user_id: int, role_id: int, institution_id: int | None = None
    ) -> None:
        pass

    @abstractmethod
    def remove_role(
        self, user_id: int, role_id: int, institution_id: int | None = None
    ) -> None:
        pass

    @abstractmethod
    def assign_permission(
        self, user_id: int, permission_id: int, institution_id: int | None = None
    ) -> None:
        pass

    @abstractmethod
    def remove_permission(
        self, user_id: int, permission_id: int, institution_id: int | None = None
    ) -> None:
        pass

    @abstractmethod
    def get_user_grants(self, user_id: int) -> UserGrant:
        pass

    @abstractmethod
    def get_id(self, pid: UUID) -> int:
        pass
