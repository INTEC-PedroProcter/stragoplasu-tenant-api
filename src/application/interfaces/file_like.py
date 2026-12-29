# from collections.abc import Buffer
from typing import Protocol


class FileLike(Protocol):
    def read(self, size: int | None = -1, /) -> bytes:
        ...