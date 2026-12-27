from dataclasses import dataclass, field
from datetime import datetime
from domain.helpers.get_utc_datetime import get_utc_now

@dataclass
class UserOrganization:
    id: int
    user_id: int
    organization_id: int
    created_by: int
    created_at: datetime = field(default_factory=get_utc_now)
    is_enabled: bool = True