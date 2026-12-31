from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AssignRoleCommand:
    user_pid: UUID
    role_id: int
    institution_id: int | None = None