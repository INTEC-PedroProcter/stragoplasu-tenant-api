from dataclasses import dataclass


@dataclass(frozen=True)
class OrganizationType:
    id: int
    name: str
    description: str | None
