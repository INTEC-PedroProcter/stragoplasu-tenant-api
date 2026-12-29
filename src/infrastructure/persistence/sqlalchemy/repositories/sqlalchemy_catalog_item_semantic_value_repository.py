from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from application.exceptions import (
    CatalogItemNotFound,
    CatalogItemSemanticValueNotFound,
)
from domain.entities import CatalogItemSemanticValue
from domain.repositories import CatalogItemSemanticValueRepository
from infrastructure.persistence.sqlalchemy.models import (
    CatalogItemModel,
    CatalogItemSemanticValueModel,
)


class SQLAlchemyCatalogItemSemanticValueRepository(
    CatalogItemSemanticValueRepository
):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> List[CatalogItemSemanticValue]:
        stmt = select(CatalogItemSemanticValueModel)
        models = self.session.scalars(stmt)
        return [self._model_to_entity(model) for model in models]

    def list_by_catalog_type_id(
        self, catalog_type_id: int
    ) -> List[CatalogItemSemanticValue]:
        stmt = select(CatalogItemSemanticValueModel).where(
            CatalogItemSemanticValueModel.catalog_type_id == catalog_type_id
        )
        models = self.session.scalars(stmt)
        return [self._model_to_entity(model) for model in models]

    def get_by_id(self, id: int) -> CatalogItemSemanticValue:
        model = self.session.get(CatalogItemSemanticValueModel, id)
        if model is None:
            raise CatalogItemSemanticValueNotFound(
                f"Catalog item semantic value ({id}) not found."
            )
        return self._model_to_entity(model)

    def get_by_pid(self, pid: UUID) -> CatalogItemSemanticValue:
        stmt = select(CatalogItemSemanticValueModel).where(
            CatalogItemSemanticValueModel.pid == pid
        )
        model = self.session.scalar(stmt)
        if model is None:
            raise CatalogItemSemanticValueNotFound(
                f"Catalog item semantic value ({pid}) not found."
            )
        return self._model_to_entity(model)

    def get_by_catalog_item_id(
        self, catalog_item_id: int
    ) -> CatalogItemSemanticValue:
        item = self.session.get(CatalogItemModel, catalog_item_id)
        if item is None:
            raise CatalogItemNotFound(f"Catalog item ({catalog_item_id}) not found.")
        return self.get_by_id(item.semantic_value_id)

    @staticmethod
    def _model_to_entity(
        model: CatalogItemSemanticValueModel,
    ) -> CatalogItemSemanticValue:
        return CatalogItemSemanticValue(
            id=model.id,
            catalog_type_id=model.catalog_type_id,
            code=model.code,
            name=model.name,
            description=model.description,
            pid=model.pid,
        )