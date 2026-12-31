from dataclasses import dataclass

from .user_response import UserResponse


@dataclass(frozen=True)
class PaginatedUsersResponse:
    items: list[UserResponse]
    total: int
    offset: int
    limit: int