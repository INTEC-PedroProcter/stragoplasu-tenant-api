from abc import ABC, abstractmethod
from typing import Optional, List
from domain.entities import Role


class RoleRepository(ABC):
    @abstractmethod
    def get(self, id: int | None = None, name: str | None = None) -> Optional[Role]:
        pass

    @abstractmethod
    def list(self) -> List[Role]:
        pass

    @abstractmethod
    def list_by_user(
        self, user_id: int, institution_id: int | None = None
    ) -> List[Role]:
        pass

    @abstractmethod
    def list_by_institution(self, institution_id: int) -> List[Role]:
        pass

    @abstractmethod
    def create(self, role: Role) -> Role:
        pass

    @abstractmethod
    def grant_permission(self, role_id: int, permission_id: int) -> None:
        pass

    @abstractmethod
    def revoke_permission(self, role_id: int, permission_id: int) -> None:
        pass
