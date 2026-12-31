from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from domain.entities import Institution, InstitutionStatus


class InstitutionRepository(ABC):
    @abstractmethod
    def list(self) -> List[Institution]:
        pass

    @abstractmethod
    def list_paginated(self, offset: int, limit: int) -> tuple[List[Institution], int]:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> Institution:
        pass

    @abstractmethod
    def get_by_pid(self, pid: UUID) -> Institution:
        pass

    @abstractmethod
    def get_status_by_name(self, name: str) -> InstitutionStatus:
        """Return the InstitutionStatus by its name."""
        pass

    @abstractmethod
    def create(
        self,
        name: str,
        rnc: str,
        status_id: int,
        created_by: int
    ) -> Institution:
        pass

    @abstractmethod
    def update(self, institution: Institution) -> Institution:
        pass

    @abstractmethod
    def update_status(
        self, institution_id: int, status_id: int, updated_by: int
    ) -> Institution:
        pass

    @abstractmethod
    def delete(self, institution_id: int) -> None:
        pass
