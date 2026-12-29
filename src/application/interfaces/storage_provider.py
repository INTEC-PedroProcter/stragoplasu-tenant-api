from abc import ABC, abstractmethod
from application.interfaces.file_like import FileLike


class StorageProvider(ABC):
    @abstractmethod
    def save_file(
        self, file: FileLike, path: str
    ) -> str:
        pass

    @abstractmethod
    def delete_file(self, path: str) -> None:
        pass
