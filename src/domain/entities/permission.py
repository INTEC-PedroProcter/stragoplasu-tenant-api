from dataclasses import dataclass

@dataclass(frozen=True)
class Permission:
    id: int
    name: str
    description: str | None