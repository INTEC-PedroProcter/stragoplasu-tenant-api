from typing import List
from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from application.exceptions import (
    OrganizationNotFound,
    UserProfileNotFound,
    OrganizationTypeNotFound,
    UserOrganizationNotFound,
)
from domain.entities import Organization, OrganizationType
from domain.repositories import OrganizationRepository
from infrastructure.persistence.sqlalchemy.models import (
    OrganizationModel,
    UserProfileModel,
    UserOrganizationModel,
    OrganizationTypeModel,
)


class SQLAlchemyOrganizationRepository(OrganizationRepository):
    def __init__(self, session: Session):
        self.session = session

    def list(self) -> List[Organization]:
        stmt = select(OrganizationModel)
        models = self.session.scalars(stmt)
        return [self._model_to_entity(m) for m in models]

    def list_paginated(self, offset: int, limit: int) -> tuple[List[Organization], int]:
        total = self.session.scalar(select(func.count()).select_from(OrganizationModel))
        stmt = (
            select(OrganizationModel)
            .order_by(OrganizationModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def list_by_institution_paginated(
        self, institution_id: int, offset: int, limit: int
    ) -> tuple[List[Organization], int]:
        total = self.session.scalar(
            select(func.count()).select_from(OrganizationModel).where(
                OrganizationModel.institution_id == institution_id
            )
        )
        stmt = (
            select(OrganizationModel)
            .where(OrganizationModel.institution_id == institution_id)
            .order_by(OrganizationModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def list_types(self) -> List[OrganizationType]:
        stmt = select(OrganizationTypeModel)
        models = self.session.scalars(stmt)
        return [
            OrganizationType(model.id, model.name, model.description) for model in models
        ]

    def list_by_parent_organization_id(self, parent_organization_id: int) -> List[Organization]:
        stmt = select(OrganizationModel).where(
            OrganizationModel.parent_organization_id == parent_organization_id
        )
        models = self.session.scalars(stmt)
        return [self._model_to_entity(model) for model in models]

    def get_by_id(self, id: int) -> Organization:
        model = self.session.get(OrganizationModel, id)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise OrganizationNotFound(f"Organization ({id}) not found.")

    def get_by_pid(self, pid: UUID) -> Organization:
        stmt = select(OrganizationModel).where(OrganizationModel.pid == pid)
        model = self.session.scalar(stmt)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise OrganizationNotFound(f"Organization ({pid}) not found.")

    def get_type_by_name(self, name: str) -> OrganizationType:
        stmt = select(OrganizationTypeModel).where(OrganizationTypeModel.name == name)
        model = self.session.scalar(stmt)

        if model is not None:
            return OrganizationType(model.id, model.name, model.description)
        else:
            raise OrganizationTypeNotFound(f"Organization Type ({name}) not found.")

    def create(
        self,
        name: str,
        type_id: int,
        institution_id: int,
        created_by: int,
        parent_org_id: int | None,
    ) -> Organization:
        entity = Organization(
            name=name,
            type_id=type_id,
            institution_id=institution_id,
            parent_organization_id=parent_org_id,
            created_by=created_by,
        )
        model = self._entity_to_model(entity)
        model.code = entity.pid.hex

        self.session.add(model)

        return entity

    def update(self, organization: Organization) -> Organization:
        model = self.session.get(OrganizationModel, organization.id)

        if model is not None:
            model.type_id = organization.type_id
            model.institution_id = organization.institution_id
            model.parent_organization_id = organization.parent_organization_id
            model.name = organization.name
            model.is_enabled = organization.is_enabled
            model.updated_by = organization.updated_by
            self.session.flush()
            return self._model_to_entity(model)
        else:
            raise OrganizationNotFound(f"Organization ({id}) not found.")

    def disable(self, organization_id: int) -> None:
        model = self.session.get(OrganizationModel, organization_id)

        if model is not None:
            model.is_enabled = False
        else:
            raise OrganizationNotFound(f"Organization ({id}) not found.")

    def delete(self, organization_id: int) -> None:
        model = self.session.get(OrganizationModel, organization_id)

        if model is not None:
            self.session.delete(model)
        else:
            raise OrganizationNotFound(f"Organization ({id}) not found.")

    def add_user_to_organization(self, user_id: int, organization_id: int) -> None:
        user = self.session.get(UserProfileModel, user_id)
        organization = self.session.get(OrganizationModel, organization_id)

        if user is None:
            raise UserProfileNotFound(f"User Profile ({id}) not found.")
        elif organization is None:
            raise OrganizationNotFound(f"Organization ({id}) not found.")

        user_organization = UserOrganizationModel(
            user_id=user_id, organization_id=organization_id
        )
        self.session.add(user_organization)

    def remove_user_from_organization(self, user_id: int, organization_id: int) -> None:
        stmt = select(UserOrganizationModel).where(
            UserOrganizationModel.user_id == user_id,
            UserOrganizationModel.organization_id == organization_id,
        )
        user_organization = self.session.scalar(stmt)

        if user_organization is None:
            raise UserOrganizationNotFound(
                f"User ({user_id}) is not linked to Organization ({organization_id})."
            )

        self.session.delete(user_organization)

    def _model_to_entity(self, model: OrganizationModel):
        return Organization(
            id=model.id,
            pid=model.pid,
            type_id=model.type_id,
            institution_id=model.institution_id,
            parent_organization_id=model.parent_organization_id,
            name=model.name,
            is_enabled=model.is_enabled,
            created_by=model.created_by,
            created_at=model.created_at,
            updated_by=model.updated_by,
            updated_at=model.updated_at,
        )

    def _entity_to_model(self, entity: Organization):
        return OrganizationModel(
            id=entity.id,
            pid=entity.pid,
            type_id=entity.type_id,
            institution_id=entity.institution_id,
            parent_organization_id=entity.parent_organization_id,
            name=entity.name,
            is_enabled=entity.is_enabled,
            created_by=entity.created_by,
            created_at=entity.created_at,
            updated_by=entity.updated_by,
            updated_at=entity.updated_at,
        )
