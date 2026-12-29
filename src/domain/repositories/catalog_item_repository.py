from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from domain.entities import CatalogItem


class CatalogItemRepository(ABC):
	@abstractmethod
	def list(self) -> List[CatalogItem]:
		pass

	@abstractmethod
	def list_by_catalog_id(self, catalog_id: int) -> List[CatalogItem]:
		pass

	@abstractmethod
	def get_by_id(self, id: int) -> CatalogItem:
		pass

	@abstractmethod
	def get_by_pid(self, pid: UUID) -> CatalogItem:
		pass

	@abstractmethod
	def create(
		self,
		catalog_id: int,
		name: str,
		description: str | None,
		semantic_value_id: int,
		created_by: int,
	) -> CatalogItem:
		pass

	@abstractmethod
	def update(self, catalog_item: CatalogItem) -> CatalogItem:
		pass

	@abstractmethod
	def disable(self, catalog_item_id: int) -> None:
		pass

	@abstractmethod
	def delete(self, catalog_item_id: int) -> None:
		pass
