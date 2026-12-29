from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from application.exceptions import (
	CatalogNotFound,
	CatalogTypeNotFound,
	InstitutionNotFound,
	UserProfileNotFound,
)
from domain.entities import Catalog, CatalogType
from domain.repositories import CatalogRepository
from infrastructure.persistence.sqlalchemy.models import (
	CatalogModel,
	CatalogTypeModel,
	InstitutionModel,
	UserProfileModel,
)


class SQLAlchemyCatalogRepository(CatalogRepository):
	def __init__(self, session: Session) -> None:
		self.session = session

	def list_types(self) -> List[CatalogType]:
		stmt = select(CatalogTypeModel)
		models = self.session.scalars(stmt)
		return [
			CatalogType(
				id=model.id,
				name=model.name,
				description=model.description,
			)
			for model in models
		]

	def list(self) -> List[Catalog]:
		stmt = select(CatalogModel)
		models = self.session.scalars(stmt)
		return [self._model_to_entity(model) for model in models]

	def get_by_id(self, id: int) -> Catalog:
		model = self.session.get(CatalogModel, id)
		if model is None:
			raise CatalogNotFound(f"Catalog ({id}) not found.")
		return self._model_to_entity(model)

	def get_by_pid(self, pid: UUID) -> Catalog:
		stmt = select(CatalogModel).where(CatalogModel.pid == pid)
		model = self.session.scalar(stmt)
		if model is None:
			raise CatalogNotFound(f"Catalog ({pid}) not found.")
		return self._model_to_entity(model)

	def create(
		self,
		catalog_type_id: int,
		name: str,
		description: str | None,
		institution_id: int | None,
		created_by: int,
	) -> Catalog:
		catalog_type = self.session.get(CatalogTypeModel, catalog_type_id)
		if catalog_type is None:
			raise CatalogTypeNotFound(
				f"Catalog type ({catalog_type_id}) not found."
			)

		if institution_id is not None:
			institution = self.session.get(InstitutionModel, institution_id)
			if institution is None:
				raise InstitutionNotFound(f"Institution ({institution_id}) not found.")

		creator = self.session.get(UserProfileModel, created_by)
		if creator is None:
			raise UserProfileNotFound(f"User Profile ({created_by}) not found.")

		entity = Catalog(
			id=None,
			catalog_type_id=catalog_type_id,
			name=name,
			description=description,
			institution_id=institution_id,
			created_by=created_by,
		)
		model = self._entity_to_model(entity)
		self.session.add(model)
		self.session.flush()
		return self._model_to_entity(model)

	def update(self, catalog: Catalog) -> Catalog:
		model = self.session.get(CatalogModel, catalog.id)
		if model is None:
			raise CatalogNotFound(f"Catalog ({catalog.id}) not found.")

		catalog_type = self.session.get(CatalogTypeModel, catalog.catalog_type_id)
		if catalog_type is None:
			raise CatalogTypeNotFound(
				f"Catalog type ({catalog.catalog_type_id}) not found."
			)

		if catalog.institution_id is not None:
			institution = self.session.get(InstitutionModel, catalog.institution_id)
			if institution is None:
				raise InstitutionNotFound(
					f"Institution ({catalog.institution_id}) not found."
				)

		model.catalog_type_id = catalog.catalog_type_id
		model.name = catalog.name
		model.description = catalog.description
		model.institution_id = catalog.institution_id
		model.is_enabled = catalog.is_enabled
		model.updated_by = catalog.updated_by
		self.session.flush()
		return self._model_to_entity(model)

	def disable(self, catalog_id: int) -> None:
		model = self.session.get(CatalogModel, catalog_id)
		if model is None:
			raise CatalogNotFound(f"Catalog ({catalog_id}) not found.")
		model.is_enabled = False
		self.session.flush()

	def delete(self, catalog_id: int) -> None:
		model = self.session.get(CatalogModel, catalog_id)
		if model is None:
			raise CatalogNotFound(f"Catalog ({catalog_id}) not found.")
		self.session.delete(model)

	@staticmethod
	def _model_to_entity(model: CatalogModel) -> Catalog:
		return Catalog(
			id=model.id,
			pid=model.pid,
			catalog_type_id=model.catalog_type_id,
			name=model.name,
			description=model.description,
			institution_id=model.institution_id,
			created_by=model.created_by,
			is_enabled=model.is_enabled,
			created_at=model.created_at,
			updated_by=model.updated_by,
			updated_at=model.updated_at,
		)

	@staticmethod
	def _entity_to_model(entity: Catalog) -> CatalogModel:
		return CatalogModel(
			id=entity.id,
			pid=entity.pid,
			catalog_type_id=entity.catalog_type_id,
			name=entity.name,
			description=entity.description,
			institution_id=entity.institution_id,
			created_by=entity.created_by,
			is_enabled=entity.is_enabled,
			created_at=entity.created_at,
			updated_by=entity.updated_by,
			updated_at=entity.updated_at,
		)
