from dataclasses import dataclass

from .institution_response import InstitutionResponse


@dataclass(frozen=True)
class PaginatedInstitutionsResponse:
    items: list[InstitutionResponse]
    total: int
    offset: int
    limit: int