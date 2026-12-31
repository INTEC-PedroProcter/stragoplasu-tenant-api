from domain.entities import UserGrant
from domain.exceptions import PermissionDeniedError


class AuthorizationService:
    def has_permission(
        self, user_grants: UserGrant, permission: str, institutions: list[int | None]
    ) -> bool:
        return any(
            permission == p.name and p.institution in institutions
            for p in user_grants.permissions
        )

    def require_permission(
        self,
        user_grants: UserGrant,
        permission: str,
        institution: int | None,
        allow_staff_access: bool = True,
    ) -> None:
        """
        Raise PermissionDeniedError if the user does not have the permission for the institution. \n\n
        If institution is None, it will require a global permission to not raise. \n
        If institution is None, but allow_staff_access if False, raise ValueError. \n
        If institution is not None, set allow_staff_access to grant access for permission without a scope.
        """

        scope = [institution]

        if allow_staff_access:
            scope.append(None)

        if institution is None and not allow_staff_access:
            raise ValueError("If institution is None, allow_staff_access must be True")

        if not self.has_permission(user_grants, permission, scope):
            raise PermissionDeniedError(f"Permission required: {permission}")
