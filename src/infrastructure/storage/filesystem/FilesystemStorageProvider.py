from pathlib import Path
from shutil import copyfileobj
from application.interfaces import StorageProvider, FileLike


class FilesystemStorageProvider(StorageProvider):

    def __init__(self, base_dir: str, root_path: str):
        self.root = Path(base_dir).joinpath(root_path).resolve()

    def _resolve_path(self, path: str) -> Path:
        relative_path = Path(path)

        if relative_path.is_absolute():
            raise ValueError("Absolute paths are not allowed")

        full_path = (self.root / relative_path).resolve()

        if not full_path.is_relative_to(self.root):
            raise ValueError("Path is outside the storage directory")

        return full_path

    def save_file(self, file: FileLike, path: str) -> str:
        full_path = self._resolve_path(path)

        full_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with full_path.open("wb") as output:
            copyfileobj(file, output)

        return path

    def delete_file(self, path: str) -> None:
        full_path = self._resolve_path(path)
        full_path.unlink(missing_ok=True)