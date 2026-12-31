from dataclasses import dataclass

from application.responses.user_reponse import UserResponse


@dataclass(frozen=True)
class PaginatedInstitutionUsersResponse:
    items: list[UserResponse]
    total: int
    offset: int
    limit: int