from abc import ABC, abstractmethod
from typing import Optional, Any
from domain.entities import Permission


class PermissionRepository(ABC):
    @abstractmethod
    def get(self, id: int | None, name: str | None) -> Optional[Permission]:
        pass

    @abstractmethod
    def list(self) -> list[Permission]:
        pass

    @abstractmethod
    def list_by_role(self, role_id: int) -> list[Permission]:
        pass

    @abstractmethod
    def list_by_user(
        self, user_id: int, institution_id: int | None = None
    ) -> list[Permission]:
        pass

    @abstractmethod
    def list_effective_by_user(
        self, user_id: int, institution_id: int
    ) -> list[Permission]:
        pass
