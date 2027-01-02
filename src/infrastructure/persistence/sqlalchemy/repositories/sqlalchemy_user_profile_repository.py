from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from domain.repositories import UserProfileRepository
from domain.entities import (
    UserProfile,
    UserGrant,
    ScopedPermission,
    ScopedUserOrganization,
    ScopedRole,
)
from infrastructure.persistence.sqlalchemy.models import (
    UserProfileModel,
    RoleModel,
    PermissionModel,
    InstitutionModel,
    UserRoleModel,
    UserPermissionModel,
    UserOrganizationModel,
    OrganizationModel,
)
from application.exceptions import (
    UserProfileNotFound,
    InstitutionNotFound,
    RoleNotFound,
    PermissionNotFound,
)


class SQLAlchemyUserProfileRepository(UserProfileRepository):
    def __init__(self, session: Session):
        self.session = session

    def list(self) -> list[UserProfile]:
        models = self.session.query(UserProfileModel).all()
        return [self._model_to_entity(model) for model in models]

    def list_paginated(self, offset: int, limit: int) -> tuple[list[UserProfile], int]:
        total = self.session.scalar(select(func.count()).select_from(UserProfileModel))
        stmt = (
            select(UserProfileModel)
            .order_by(UserProfileModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def list_by_institution_paginated(
        self, institution_id: int, offset: int, limit: int
    ) -> tuple[list[UserProfile], int]:
        matching_users = (
            select(UserProfileModel.id)
            .join(
                UserOrganizationModel,
                UserOrganizationModel.user_id == UserProfileModel.id,
            )
            .join(
                OrganizationModel,
                OrganizationModel.id == UserOrganizationModel.organization_id,
            )
            .where(
                OrganizationModel.institution_id == institution_id,
                OrganizationModel.is_enabled.is_(True),
                UserOrganizationModel.is_enabled.is_(True),
            )
            .distinct()
            .subquery()
        )
        total = self.session.scalar(select(func.count()).select_from(matching_users))
        stmt = (
            select(UserProfileModel)
            .where(UserProfileModel.id.in_(select(matching_users.c.id)))
            .order_by(UserProfileModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def list_by_organization(self, organization_id: int) -> list[UserProfile]:
        stmt = (
            select(UserProfileModel)
            .join(
                UserOrganizationModel,
                UserOrganizationModel.user_id == UserProfileModel.id,
            )
            .where(
                UserOrganizationModel.organization_id == organization_id,
                UserOrganizationModel.is_enabled.is_(True),
            )
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models]

    def list_by_organization_paginated(
        self, organization_id: int, offset: int, limit: int
    ) -> tuple[list[UserProfile], int]:
        matching_users = (
            select(UserProfileModel.id)
            .join(
                UserOrganizationModel,
                UserOrganizationModel.user_id == UserProfileModel.id,
            )
            .where(
                UserOrganizationModel.organization_id == organization_id,
                UserOrganizationModel.is_enabled.is_(True),
            )
            .distinct()
            .subquery()
        )
        total = self.session.scalar(select(func.count()).select_from(matching_users))
        stmt = (
            select(UserProfileModel)
            .where(UserProfileModel.id.in_(select(matching_users.c.id)))
            .order_by(UserProfileModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def get_by_id(self, id: int) -> UserProfile:
        model = self._get(id)
        return self._model_to_entity(model)

    def get_by_pid(self, pid: UUID) -> UserProfile:
        stmt = select(UserProfileModel).where(UserProfileModel.pid == pid)
        model = self.session.scalar(stmt)

        if model:
            return self._model_to_entity(model)
        else:
            raise UserProfileNotFound(f"UserProfile with pid {pid} not found.")

    def get_by_keycloak_id(self, kid: UUID) -> UserProfile:
        stmt = select(UserProfileModel).where(UserProfileModel.keycloak_user_id == kid)
        model = self.session.scalar(stmt)

        if model:
            return self._model_to_entity(model)
        else:
            raise UserProfileNotFound(f"UserProfile with keycloak_id {kid} not found.")

    def create(
        self,
        user_id: UUID,
        first_name: str,
        last_name: str,
        email: str,
        created_by: int | None,
    ) -> UserProfile:
        user_profile = UserProfile(
            keycloak_user_id=user_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            created_by=created_by,
        )
        model = self._entity_to_model(user_profile)
        self.session.add(model)
        return self._model_to_entity(model)

    def update(self, user_profile: UserProfile) -> UserProfile:
        model = self.session.query(UserProfileModel).get(user_profile.id)
        if model:
            model.keycloak_user_id = user_profile.keycloak_user_id
            model.first_name = user_profile.first_name
            model.last_name = user_profile.last_name
            model.email = user_profile.email
            model.is_enabled = user_profile.is_enabled
            model.updated_at = user_profile.updated_at
            model.updated_by = user_profile.updated_by
            return self._model_to_entity(model)
        else:
            raise UserProfileNotFound(
                f"UserProfile with id {user_profile.id} not found."
            )

    def disable(self, user_profile_id: int) -> None:
        model = self._get(user_profile_id)
        model.is_enabled = False

    def delete(self, user_profile_id: int) -> None:
        model = self._get(user_profile_id)
        self.session.delete(model)

    def assign_role(
        self, user_id: int, role_id: int, institution_id: int | None = None
    ) -> None:
        user_profile = self.session.get(UserProfileModel, user_id)
        role = self.session.get(RoleModel, role_id)

        if user_profile is None:
            raise UserProfileNotFound(f"UserProfile with id {user_id} not found.")
        elif role is None:
            raise RoleNotFound(f"Role with id {role_id} not found.")
        elif institution_id is not None:
            institution = self.session.get(InstitutionModel, institution_id)

            if institution is None:
                raise InstitutionNotFound(
                    f"Institution with id {institution_id} not found."
                )

        user_role = UserRoleModel(
            user_id=user_id, role_id=role_id, institution_id=institution_id
        )

        self.session.add(user_role)

    def remove_role(
        self, user_id: int, role_id: int, institution_id: int | None = None
    ) -> None:
        query = self.session.query(UserRoleModel).filter_by(
            user_id=user_id, role_id=role_id, institution_id=institution_id
        )

        user_role = query.first()

        if user_role is None:
            raise RoleNotFound(
                f"User ({user_id}) does not have Role ({role_id}) (for institution - {institution_id})."
            )

        self.session.delete(user_role)

    def assign_permission(
        self, user_id: int, permission_id: int, institution_id: int | None = None
    ) -> None:
        user_profile = self.session.get(UserProfileModel, user_id)
        permission = self.session.get(PermissionModel, permission_id)

        if user_profile is None:
            raise UserProfileNotFound(f"UserProfile with id {user_id} not found.")
        elif permission is None:
            raise PermissionNotFound(f"Permission with id {permission_id} not found.")
        elif institution_id is not None:
            institution = self.session.get(InstitutionModel, institution_id)

            if institution is None:
                raise InstitutionNotFound(
                    f"Institution with id {institution_id} not found."
                )

        user_role = UserPermissionModel(
            user_id=user_id, permission_id=permission_id, institution_id=institution_id
        )

        self.session.add(user_role)

    def remove_permission(
        self, user_id: int, permission_id: int, institution_id: int | None = None
    ) -> None:
        query = self.session.query(UserPermissionModel).filter_by(
            user_id=user_id, permission_id=permission_id, institution_id=institution_id
        )

        user_role = query.first()

        if user_role is None:
            raise PermissionNotFound(
                f"User ({user_id}) does not have Permission ({permission_id}) (for institution - {institution_id})."
            )

        self.session.delete(user_role)

    def get_user_grants(self, user_id: int) -> UserGrant:
        user_profile = self._get(user_id)

        orgs = tuple(
            ScopedUserOrganization.create(
                user_org.organization.institution_id,
                user_org.is_enabled,
                user_org.organization.is_enabled,
            )
            for user_org in user_profile.organizations
        )
        roles = tuple(
            ScopedRole.create(
                user_role.role.is_global,
                tuple(
                    ScopedPermission(
                        role_perm.permission.name, user_role.institution_id
                    )
                    for role_perm in user_role.role.permissions
                ),
            )
            for user_role in user_profile.role_assignments
        )

        return UserGrant.create(self._model_to_entity(user_profile), orgs, roles)

    def get_id(self, pid) -> int:
        stmt = select(UserProfileModel).where(UserProfileModel.pid == pid)
        model = self.session.scalar(stmt)

        if model:
            return model.id
        else:
            raise UserProfileNotFound(f"UserProfile with pid {pid} not found.")

    def _get(self, id: int) -> UserProfileModel:
        user_profile = self.session.get(UserProfileModel, id)
        if user_profile is None:
            raise UserProfileNotFound(f"UserProfile with id {id} not found.")

        return user_profile

    def _model_to_entity(self, model: UserProfileModel):
        return UserProfile(
            id=model.id,
            pid=model.pid,
            keycloak_user_id=model.keycloak_user_id,
            first_name=model.first_name,
            last_name=model.last_name,
            email=model.email,
            is_enabled=model.is_enabled,
            created_at=model.created_at,
            created_by=model.created_by,
            updated_at=model.updated_at,
            updated_by=model.updated_by,
        )

    def _entity_to_model(self, entity: UserProfile):
        return UserProfileModel(
            id=entity.id,
            pid=entity.pid,
            keycloak_user_id=entity.keycloak_user_id,
            first_name=entity.first_name,
            last_name=entity.last_name,
            email=entity.email,
            is_enabled=entity.is_enabled,
            created_at=entity.created_at,
            created_by=entity.created_by,
            updated_at=entity.updated_at,
            updated_by=entity.updated_by,
        )
