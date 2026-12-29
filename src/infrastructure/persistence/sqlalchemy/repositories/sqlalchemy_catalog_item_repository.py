from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from application.exceptions import (
    CatalogItemNotFound,
    CatalogItemSemanticValueNotFound,
    CatalogNotFound,
    UserProfileNotFound,
)
from domain.entities import CatalogItem
from domain.repositories import CatalogItemRepository
from infrastructure.persistence.sqlalchemy.models import (
    CatalogItemModel,
    CatalogItemSemanticValueModel,
    CatalogModel,
    UserProfileModel,
)


class SQLAlchemyCatalogItemRepository(CatalogItemRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> List[CatalogItem]:
        stmt = select(CatalogItemModel)
        models = self.session.scalars(stmt)
        return [self._model_to_entity(model) for model in models]

    def list_by_catalog_id(self, catalog_id: int) -> List[CatalogItem]:
        catalog = self.session.get(CatalogModel, catalog_id)
        if catalog is None:
            raise CatalogNotFound(f"Catalog ({catalog_id}) not found.")

        stmt = select(CatalogItemModel).where(
            CatalogItemModel.catalog_id == catalog_id
        )
        models = self.session.scalars(stmt)
        return [self._model_to_entity(model) for model in models]

    def get_by_id(self, id: int) -> CatalogItem:
        model = self.session.get(CatalogItemModel, id)
        if model is None:
            raise CatalogItemNotFound(f"Catalog item ({id}) not found.")
        return self._model_to_entity(model)

    def get_by_pid(self, pid: UUID) -> CatalogItem:
        stmt = select(CatalogItemModel).where(CatalogItemModel.pid == pid)
        model = self.session.scalar(stmt)
        if model is None:
            raise CatalogItemNotFound(f"Catalog item ({pid}) not found.")
        return self._model_to_entity(model)

    def create(
        self,
        catalog_id: int,
        name: str,
        description: str | None,
        semantic_value_id: int,
        created_by: int,
    ) -> CatalogItem:
        catalog = self.session.get(CatalogModel, catalog_id)
        if catalog is None:
            raise CatalogNotFound(f"Catalog ({catalog_id}) not found.")

        semantic_value = self.session.get(
            CatalogItemSemanticValueModel, semantic_value_id
        )
        if (
            semantic_value is None
            or semantic_value.catalog_type_id != catalog.catalog_type_id
        ):
            raise CatalogItemSemanticValueNotFound(
                f"Semantic value ({semantic_value_id}) not found for catalog type "
                f"({catalog.catalog_type_id})."
            )

        creator = self.session.get(UserProfileModel, created_by)
        if creator is None:
            raise UserProfileNotFound(f"User Profile ({created_by}) not found.")

        entity = CatalogItem(
            id=None,
            catalog_id=catalog_id,
            catalog_type_id=catalog.catalog_type_id,
            name=name,
            description=description,
            created_by=created_by,
            semantic_value_id=semantic_value_id,
        )
        model = self._entity_to_model(entity)
        self.session.add(model)
        self.session.flush()
        return self._model_to_entity(model)

    def update(self, catalog_item: CatalogItem) -> CatalogItem:
        model = self.session.get(CatalogItemModel, catalog_item.id)
        if model is None:
            raise CatalogItemNotFound(
                f"Catalog item ({catalog_item.id}) not found."
            )

        catalog = self.session.get(CatalogModel, catalog_item.catalog_id)
        if catalog is None:
            raise CatalogNotFound(f"Catalog ({catalog_item.catalog_id}) not found.")

        semantic_value_id = catalog_item.semantic_value_id
        semantic_value = (
            self.session.get(CatalogItemSemanticValueModel, semantic_value_id)
            if semantic_value_id is not None
            else None
        )
        if (
            semantic_value is None
            or semantic_value.catalog_type_id != catalog.catalog_type_id
        ):
            raise CatalogItemSemanticValueNotFound(
                f"Semantic value ({semantic_value_id}) not found for catalog type "
                f"({catalog.catalog_type_id})."
            )

        if catalog_item.updated_by is not None:
            updater = self.session.get(UserProfileModel, catalog_item.updated_by)
            if updater is None:
                raise UserProfileNotFound(
                    f"User Profile ({catalog_item.updated_by}) not found."
                )

        model.catalog_id = catalog_item.catalog_id
        model.catalog_type_id = catalog.catalog_type_id
        model.name = catalog_item.name
        model.description = catalog_item.description
        model.semantic_value_id = semantic_value_id
        model.is_enabled = catalog_item.is_enabled
        model.updated_by = catalog_item.updated_by
        self.session.flush()
        return self._model_to_entity(model)

    def disable(self, catalog_item_id: int) -> None:
        model = self.session.get(CatalogItemModel, catalog_item_id)
        if model is None:
            raise CatalogItemNotFound(f"Catalog item ({catalog_item_id}) not found.")
        model.is_enabled = False
        self.session.flush()

    def delete(self, catalog_item_id: int) -> None:
        model = self.session.get(CatalogItemModel, catalog_item_id)
        if model is None:
            raise CatalogItemNotFound(f"Catalog item ({catalog_item_id}) not found.")
        self.session.delete(model)

    @staticmethod
    def _model_to_entity(model: CatalogItemModel) -> CatalogItem:
        return CatalogItem(
            id=model.id,
            catalog_id=model.catalog_id,
            catalog_type_id=model.catalog_type_id,
            name=model.name,
            description=model.description,
            created_by=model.created_by,
            pid=model.pid,
            semantic_value_id=model.semantic_value_id,
            is_enabled=model.is_enabled,
            created_at=model.created_at,
            updated_by=model.updated_by,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _entity_to_model(entity: CatalogItem) -> CatalogItemModel:
        return CatalogItemModel(
            id=entity.id,
            catalog_id=entity.catalog_id,
            catalog_type_id=entity.catalog_type_id,
            name=entity.name,
            description=entity.description,
            created_by=entity.created_by,
            pid=entity.pid,
            semantic_value_id=entity.semantic_value_id,
            is_enabled=entity.is_enabled,
            created_at=entity.created_at,
            updated_by=entity.updated_by,
            updated_at=entity.updated_at,
        )