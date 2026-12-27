from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.entities.permission import Permission
from domain.repositories import PermissionRepository
from infrastructure.persistence.sqlalchemy.models import (
    PermissionModel,
    RolePermissionModel,
    UserPermissionModel,
)


class SQLAlchemyPermissionRepository(PermissionRepository):
    def __init__(self, session: Session):
        self.session = session

    def get(self, id: int | None = None, name: str | None = None) -> Permission | None:
        if id is None and name is None:
            return None

        query = self.session.query(PermissionModel)

        if id is not None:
            query = query.filter_by(id=id)
        elif name is not None:
            query = query.filter_by(name=name)

        model = query.first()

        return self._model_to_entity(model) if model else None

    def list(self) -> list[Permission]:
        models = self.session.query(PermissionModel).all()
        return [self._model_to_entity(model) for model in models]

    def list_by_role(self, role_id: int) -> list[Permission]:
        stmt = (
            select(PermissionModel)
            .join(
                RolePermissionModel,
                PermissionModel.id == RolePermissionModel.permission_id,
            )
            .where(RolePermissionModel.role_id == role_id)
        )

        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models]

    def list_by_user(
        self, user_id: int, institution_id: int | None = None
    ) -> list[Permission]:
        stmt = (
            select(PermissionModel)
            .join(
                UserPermissionModel,
                PermissionModel.id == UserPermissionModel.permission_id,
            )
            .where(UserPermissionModel.user_id == user_id)
        )

        if institution_id is not None:
            stmt = stmt.where(UserPermissionModel.institution_id == institution_id)

        models = self.session.scalars(stmt).unique().all()
        return [self._model_to_entity(model) for model in models]

    def _model_to_entity(self, model: PermissionModel):
        return Permission(id=model.id, name=model.name, description=model.description)
