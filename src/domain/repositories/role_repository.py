from abc import ABC, abstractmethod
from typing import Any, Optional
from domain.entities import Role


class RoleRepository(ABC):
    @abstractmethod
    def get(self, id: int | None = None, name: str | None = None) -> Optional[Role]:
        pass

    @abstractmethod
    def list(self) -> list[Role]:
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
