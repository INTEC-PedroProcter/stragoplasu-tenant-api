from uuid import UUID
from dataclasses import dataclass


@dataclass
class UserResponse:
    pid: UUID
    username: str
    is_enable: bool
