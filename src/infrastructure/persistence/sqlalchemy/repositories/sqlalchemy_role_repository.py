from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.entities import Role
from domain.repositories import RoleRepository
from infrastructure.persistence.sqlalchemy.models import (
    RoleModel,
    PermissionModel,
    RolePermissionModel,
    UserRoleModel,
)


class SQLAlchemyRoleRepository(RoleRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, id: int | None = None, name: str | None = None) -> Role | None:
        if id is None and name is None:
            return None

        query = self.session.query(RoleModel)

        if id is not None:
            query = query.filter_by(id=id)
        elif name is not None:
            query = query.filter_by(name=name)

        model = query.first()

        return self._model_to_entity(model) if model else None

    def list(self) -> list[Role]:
        models = self.session.query(RoleModel).all()
        return [self._model_to_entity(model) for model in models]

    def list_by_user(
        self, user_id: int, institution_id: int | None = None
    ) -> list[Role]:
        stmt = (
            select(RoleModel)
            .join(
                UserRoleModel,
                RoleModel.id == UserRoleModel.role_id,
            )
            .where(UserRoleModel.user_id == user_id)
        )

        if institution_id is not None:
            stmt = stmt.where(UserRoleModel.institution_id == institution_id)

        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models]

    def list_by_institution(self, institution_id: int) -> list[Role]:
        stmt = (
            select(RoleModel)
            .join(
                UserRoleModel,
                RoleModel.id == UserRoleModel.role_id,
            )
            .where(UserRoleModel.institution_id == institution_id)
        )

        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models]

    def create(self, role: Role) -> Role:
        model = self._entity_to_model(role)
        self.session.add(model)
        return self._model_to_entity(model)

    def grant_permission(self, role_id: int, permission_id: int) -> None:
        role_model = self.session.query(RoleModel).get(role_id)
        permission_model = self.session.query(PermissionModel).get(permission_id)

        if role_model is not None and permission_model is not None:
            role_permission = RolePermissionModel(
                role_id=role_id, permission_id=permission_id
            )
            role_model.permissions.append(role_permission)

    def revoke_permission(self, role_id: int, permission_id: int) -> None:
        role_model = self.session.query(RoleModel).get(role_id)
        role_permission = (
            self.session.query(RolePermissionModel)
            .filter_by(role_id=role_id, permission_id=permission_id)
            .first()
        )

        if role_model is not None and role_permission is not None:
            role_model.permissions.remove(role_permission)

    def _model_to_entity(self, model):
        return Role(
            id=model.id,
            name=model.name,
            description=model.description,
            is_global=model.is_global,
        )

    def _entity_to_model(self, entity):
        return RoleModel(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            is_global=entity.is_global,
        )
