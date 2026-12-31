from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CreateUserInOrganizationCommand:
    first_names: str
    last_names: str
    email: str
    password: str
    organization_pid: UUID