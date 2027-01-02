from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class OrganizationResponse:
    pid: UUID
    name: str
    type: int
    parent_organization_pid: Optional[UUID]
    parent_organization: Optional[str]
    institution_pid: UUID
    institution: str
    is_enabled: bool
