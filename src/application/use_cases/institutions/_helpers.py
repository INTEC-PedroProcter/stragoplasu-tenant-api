from domain.entities import Institution
from application.responses.institutions import InstitutionResponse


def to_institution_response(institution: Institution) -> InstitutionResponse:
    return InstitutionResponse(
        pid=institution.pid,
        name=institution.name,
        rnc=institution.rnc,
        status_id=institution.status_id,
    )
