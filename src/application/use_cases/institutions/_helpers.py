from domain.entities import Institution
from application.responses.institutions import InstitutionResponse


DEFAULT_PAGE_LIMIT = 50
MAX_PAGE_LIMIT = 100


def to_institution_response(institution: Institution) -> InstitutionResponse:
    return InstitutionResponse(
        pid=institution.pid,
        name=institution.name,
        rnc=institution.rnc,
        status_id=institution.status_id,
    )


def validate_page(offset: int, limit: int) -> None:
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if limit < 1 or limit > MAX_PAGE_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_PAGE_LIMIT}")