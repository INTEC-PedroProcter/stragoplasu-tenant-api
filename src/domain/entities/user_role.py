from dataclasses import dataclass
from typing import Optional

@dataclass
class UserRole:
    id: int
    user_id: int
    role_id: int
    institution_id: Optional[int] = None