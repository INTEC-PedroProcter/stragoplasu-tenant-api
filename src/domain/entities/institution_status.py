from dataclasses import dataclass


@dataclass(frozen=True)
class InstitutionStatus:
    id: int
    name: str
    description: str | None
