from dataclasses import dataclass

from .organization_response import OrganizationResponse


@dataclass(frozen=True)
class PaginatedOrganizationsResponse:
    items: list[OrganizationResponse]
    total: int
    offset: int
    limit: int