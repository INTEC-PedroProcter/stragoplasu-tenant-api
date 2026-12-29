from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class CatalogType:
    id: int
    name: str
    description: Optional[str]