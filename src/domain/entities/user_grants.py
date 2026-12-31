from dataclasses import dataclass
from typing import List
from domain.entities.user_profile import UserProfile


@dataclass(frozen=True)
class ScopedPermission:
    name: str
    institution: int | None

@dataclass(frozen=True)
class UserGrant:
    user: UserProfile
    permissions: List[ScopedPermission]