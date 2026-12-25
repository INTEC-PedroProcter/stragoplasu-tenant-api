from dataclasses import dataclass

@dataclass(frozen=True)
class CatalogType:
    id: int
    name: str
    description: str