from dataclasses import dataclass


@dataclass(frozen=True)
class CreateInstitutionCommand:
    name: str
    rnc: str
    status_id: int