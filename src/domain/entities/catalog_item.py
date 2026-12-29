from uuid import UUID, uuid4
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from domain.helpers.get_utc_datetime import get_utc_now

@dataclass
class CatalogItem:
    id: Optional[int]
    catalog_id: int
    catalog_type_id: int

    name: str
    description: Optional[str]
    
    created_by: int
    pid: UUID = field(default_factory=uuid4)
    semantic_value_id: Optional[int] = None
    is_enabled: bool = True
    created_at: datetime = field(default_factory=get_utc_now)
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None