from abc import ABC, abstractmethod
from types import TracebackType
from domain.repositories import UserProfileRepository
from domain.repositories.permission_repository import PermissionRepository
from domain.repositories.role_repository import RoleRepository
from domain.repositories.catalog_repository import CatalogRepository
from domain.repositories.catalog_item_repository import CatalogItemRepository

class UnitOfWork(ABC):
    user_profiles: UserProfileRepository
    roles: RoleRepository
    permissions: PermissionRepository
    catalogs: CatalogRepository
    catalog_items: CatalogItemRepository

    @abstractmethod
    def __enter__(self) -> "UnitOfWork":
        pass

    @abstractmethod
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        pass

    @abstractmethod
    def commit(self) -> None:
        pass

    @abstractmethod
    def rollback(self) -> None:
        pass