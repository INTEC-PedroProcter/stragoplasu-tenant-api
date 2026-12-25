from uuid import UUID, uuid4
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from domain.helpers.get_utc_datetime import get_utc_now

@dataclass
class Institution:
    id: int
    rnc: str
    name: str
    status_id: int
    created_by: UUID
    pid: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=get_utc_now)
    updated_by: Optional[UUID] = None
    updated_at: Optional[datetime] = None