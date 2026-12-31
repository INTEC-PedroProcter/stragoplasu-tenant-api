from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class UpdateInstitutionCommand:
    pid: UUID
    name: str
    rnc: str
    status_id: int