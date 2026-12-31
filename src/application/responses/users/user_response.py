from dataclasses import dataclass
from uuid import UUID


@dataclass
class UserResponse:
    pid: UUID
    username: str
    is_enable: bool