from typing import Optional
from uuid import UUID, uuid4
from dataclasses import dataclass, field

@dataclass(frozen=True)
class CatalogItemSemanticValue:
    id: Optional[int]
    catalog_type_id: int
    code: str
    name: str
    description: str
    is_enabled: bool = True
    pid: UUID = field(default_factory=uuid4)