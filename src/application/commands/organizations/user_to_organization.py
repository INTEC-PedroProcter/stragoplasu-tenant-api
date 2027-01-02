from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class UserToOrganizationCommand:
    organization: UUID
    user: UUID
