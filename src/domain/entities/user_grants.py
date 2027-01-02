from dataclasses import dataclass
from typing import Tuple
from domain.entities.user_profile import UserProfile
from domain.exceptions import UserIsNotActiveError


@dataclass(frozen=True)
class ScopedPermission:
    name: str
    institution: int | None


@dataclass(frozen=True)
class ScopedRole:
    is_global: bool
    permissions: Tuple[ScopedPermission, ...]

    def __post_init__(self) -> None:
        invalid = any(
            (self.is_global and permission.institution is not None)
            or (not self.is_global and permission.institution is None)
            for permission in self.permissions
        )
        if invalid:
            raise ValueError("Role permissions must match the role's scope")

    @classmethod
    def create(cls, is_global: bool, permissions: Tuple[ScopedPermission, ...]):
        permissions = tuple(
            p
            for p in permissions
            if (is_global and p.institution is None)
            or (not is_global and p.institution is not None)
        )
        return cls(is_global, permissions)


@dataclass(frozen=True)
class ScopedUserOrganization:
    institution: int
    is_active: bool

    @classmethod
    def create(cls, institution: int, is_active: bool, is_org_active: bool):
        if not is_org_active:
            is_active = False

        return cls(institution, is_active)


@dataclass(frozen=True)
class UserGrant:
    user: UserProfile
    permissions: Tuple[ScopedPermission, ...]

    @classmethod
    def create(
        cls,
        user: UserProfile,
        organizations: Tuple[ScopedUserOrganization, ...],
        roles: Tuple[ScopedRole, ...],
    ):
        if not user.is_enabled:
            raise UserIsNotActiveError("User is not active.")
        
        institutions = [org.institution for org in organizations if org.is_active]
        filtered_role_permissions: list[ScopedPermission] = []

        for role in roles:
            for perm in role.permissions:
                if not role.is_global and perm.institution in institutions:
                    filtered_role_permissions.append(perm)
                elif role.is_global:
                    filtered_role_permissions.append(perm)

        return cls(user, tuple(filtered_role_permissions))
