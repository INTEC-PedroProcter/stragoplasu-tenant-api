from uuid import UUID
from dataclasses import dataclass


@dataclass
class UserResponse:
    pid: UUID
    username: str
    first_name: str
    last_name: str
    email: str
    is_enable: bool
