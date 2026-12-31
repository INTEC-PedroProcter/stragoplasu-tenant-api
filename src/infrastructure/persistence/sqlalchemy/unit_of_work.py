from types import TracebackType
from sqlalchemy.orm import Session, sessionmaker
from application.interfaces.unit_of_work import UnitOfWork
from infrastructure.persistence.sqlalchemy.repositories import (
    SQLAlchemyUserProfileRepository,
    SQLAlchemyRoleRepository,
    SQLAlchemyPermissionRepository,
    SQLAlchemyInstitutionRepository,
    SQLAlchemyOrganizationRepository,
    SQLAlchemyFileRepository,
    SQLAlchemyCatalogRepository,
    SQLAlchemyCatalogItemRepository,
    SQLAlchemyCatalogItemSemanticValueRepository,
)


class SQLAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: sessionmaker[Session]):
        self.session_factory = session_factory

    def __enter__(self) -> "SQLAlchemyUnitOfWork":
        self.session = self.session_factory()

        self.user_profiles = SQLAlchemyUserProfileRepository(self.session)
        self.roles = SQLAlchemyRoleRepository(self.session)
        self.permissions = SQLAlchemyPermissionRepository(self.session)
        self.institutions = SQLAlchemyInstitutionRepository(self.session)
        self.organizations = SQLAlchemyOrganizationRepository(self.session)
        self.files = SQLAlchemyFileRepository(self.session)
        self.catalogs = SQLAlchemyCatalogRepository(self.session)
        self.catalog_items = SQLAlchemyCatalogItemRepository(self.session)
        self.catalog_item_semantic_values = (
            SQLAlchemyCatalogItemSemanticValueRepository(self.session)
        )
        
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()

        self.session.close()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
