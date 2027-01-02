from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from domain.entities import Organization, OrganizationType


class OrganizationRepository(ABC):
    @abstractmethod
    def list(self) -> List[Organization]:
        pass

    @abstractmethod
    def list_paginated(self, offset: int, limit: int) -> tuple[List[Organization], int]:
        pass

    @abstractmethod
    def list_by_institution_paginated(
        self, institution_id: int, offset: int, limit: int
    ) -> tuple[List[Organization], int]:
        pass

    @abstractmethod
    def list_types(self) -> List[OrganizationType]:
        pass

    @abstractmethod
    def list_by_parent_organization_id(self, parent_organization_id: int) -> List[Organization]:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> Organization:
        pass

    @abstractmethod
    def get_by_pid(self, pid: UUID) -> Organization:
        pass

    @abstractmethod
    def get_type_by_name(self, name: str) -> OrganizationType:
        """Return the OrganizationType by name."""
        pass

    @abstractmethod
    def create(
        self,
        name: str,
        type_id: int,
        institution_id: int,
        created_by: int,
        parent_org_id: int | None,
    ) -> Organization:
        pass

    @abstractmethod
    def update(self, organization: Organization) -> Organization:
        pass

    @abstractmethod
    def disable(self, organization_id: int) -> None:
        pass

    @abstractmethod
    def delete(self, organization_id: int) -> None:
        pass

    @abstractmethod
    def add_user_to_organization(self, user_id: int, organization_id: int) -> None:
        pass

    @abstractmethod
    def remove_user_from_organization(self, user_id: int, organization_id: int) -> None:
        pass
