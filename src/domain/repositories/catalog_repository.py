from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from domain.entities import Catalog, CatalogType


class CatalogRepository(ABC):
	@abstractmethod
	def list_types(self) -> List[CatalogType]:
		pass

	@abstractmethod
	def list(self) -> List[Catalog]:
		pass

	@abstractmethod
	def get_by_id(self, id: int) -> Catalog:
		pass

	@abstractmethod
	def get_by_pid(self, pid: UUID) -> Catalog:
		pass

	@abstractmethod
	def create(
		self,
		catalog_type_id: int,
		name: str,
		description: str | None,
		institution_id: int | None,
		created_by: int,
	) -> Catalog:
		pass

	@abstractmethod
	def update(self, catalog: Catalog) -> Catalog:
		pass

	@abstractmethod
	def disable(self, catalog_id: int) -> None:
		pass

	@abstractmethod
	def delete(self, catalog_id: int) -> None:
		pass
