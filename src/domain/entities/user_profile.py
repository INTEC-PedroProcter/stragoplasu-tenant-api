from uuid import UUID, uuid4
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from domain.helpers.get_utc_datetime import get_utc_now

@dataclass
class UserProfile:
    id: int | None = None
    pid: UUID = field(default_factory=uuid4)
    keycloak_user_id: UUID = field(default_factory=uuid4)
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    is_enabled: bool = True
    created_by: Optional[int] = None
    created_at: datetime = field(default_factory=get_utc_now)
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None