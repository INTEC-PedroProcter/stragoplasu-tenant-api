from dataclasses import dataclass
from typing import Optional

@dataclass
class UserPermission:
    id: int
    user_id: int
    permission_id: int
    institution_id: Optional[int] = None