from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from domain.entities import CatalogItemSemanticValue


class CatalogItemSemanticValueRepository(ABC):
	@abstractmethod
	def list(self) -> List[CatalogItemSemanticValue]:
		pass

	@abstractmethod
	def list_by_catalog_type_id(
		self, catalog_type_id: int
	) -> List[CatalogItemSemanticValue]:
		pass

	@abstractmethod
	def get_by_id(self, id: int) -> CatalogItemSemanticValue:
		pass

	@abstractmethod
	def get_by_pid(self, pid: UUID) -> CatalogItemSemanticValue:
		pass

	@abstractmethod
	def get_by_catalog_item_id(self, catalog_item_id: int) -> CatalogItemSemanticValue:
		pass
