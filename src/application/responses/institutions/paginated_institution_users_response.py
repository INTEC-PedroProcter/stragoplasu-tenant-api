from dataclasses import dataclass

from application.responses.users import UserResponse


@dataclass(frozen=True)
class PaginatedInstitutionUsersResponse:
    items: list[UserResponse]
    total: int
    offset: int
    limit: int