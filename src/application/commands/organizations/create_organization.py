from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class CreateOrganizationCommand:
    name: str
    type: int
    parent_organization: Optional[UUID]
    institution: UUID