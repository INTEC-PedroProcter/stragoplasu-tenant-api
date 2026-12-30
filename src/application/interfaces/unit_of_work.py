from abc import ABC, abstractmethod
from types import TracebackType
from domain.repositories import UserProfileRepository
from domain.repositories.permission_repository import PermissionRepository
from domain.repositories.role_repository import RoleRepository
from domain.repositories.institution_repository import InstitutionRepository
from domain.repositories.organization_repository import OrganizationRepository
from domain.repositories.catalog_repository import CatalogRepository
from domain.repositories.catalog_item_repository import CatalogItemRepository
from domain.repositories.catalog_item_semantic_value import CatalogItemSemanticValueRepository

class UnitOfWork(ABC):
    user_profiles: UserProfileRepository
    roles: RoleRepository
    permissions: PermissionRepository
    institutions: InstitutionRepository
    organizations: OrganizationRepository
    catalogs: CatalogRepository
    catalog_items: CatalogItemRepository
    catalog_item_semantic_values: CatalogItemSemanticValueRepository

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