from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from domain.entities import FileMetadata


class FileRepository(ABC):
    @abstractmethod
    def list(self) -> List[FileMetadata]:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> FileMetadata:
        pass

    @abstractmethod
    def get_by_pid(self, pid: UUID) -> FileMetadata:
        pass

    @abstractmethod
    def create(
        self,
        name: str,
        size: int,
        extension: str,
        storage_reference: str,
        external_url: str,
        created_by: int,
        institution_id: int | None,
    ) -> FileMetadata:
        pass

    @abstractmethod
    def update(self, file_metadata: FileMetadata) -> FileMetadata:
        pass

    @abstractmethod
    def disable(self, file_id: int) -> None:
        pass

    @abstractmethod
    def delete(self, file_id: int) -> None:
        pass
