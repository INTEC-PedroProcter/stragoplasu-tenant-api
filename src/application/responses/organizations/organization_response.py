from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class OrganizationResponse:
    pid: UUID
    name: str
    type: int
    parent_organization: Optional[UUID]
    institution: UUID
    is_enabled: bool
