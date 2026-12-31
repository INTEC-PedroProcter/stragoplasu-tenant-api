from typing import List
from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from domain.repositories import InstitutionRepository
from domain.entities import Institution, InstitutionStatus
from application.exceptions import (
    InstitutionNotFound,
    InstitutionStatusNotFound,
    UserProfileNotFound,
)
from infrastructure.persistence.sqlalchemy.models import (
    InstitutionModel,
    InstitutionStatusModel,
    UserProfileModel,
)


class SQLAlchemyInstitutionRepository(InstitutionRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> List[Institution]:
        stmt = select(InstitutionModel)
        models = self.session.scalars(stmt)
        return [self._model_to_entity(m) for m in models]

    def list_paginated(self, offset: int, limit: int) -> tuple[List[Institution], int]:
        total = self.session.scalar(select(func.count()).select_from(InstitutionModel))
        stmt = (
            select(InstitutionModel)
            .order_by(InstitutionModel.id)
            .offset(offset)
            .limit(limit)
        )
        models = self.session.scalars(stmt).all()
        return [self._model_to_entity(model) for model in models], total or 0

    def get_by_id(self, id: int) -> Institution:
        model = self.session.get(InstitutionModel, id)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise InstitutionNotFound()

    def get_by_pid(self, pid: UUID) -> Institution:
        stmt = select(InstitutionModel).where(InstitutionModel.pid == pid)
        model = self.session.scalar(stmt)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise InstitutionNotFound()

    def get_status_by_name(self, name: str) -> InstitutionStatus:
        stmt = select(InstitutionStatusModel).where(InstitutionStatusModel.name == name)
        model = self.session.scalar(stmt)

        if model is not None:
            return InstitutionStatus(model.id, model.name, model.description)
        else:
            raise InstitutionStatusNotFound()

    def create(
        self, name: str, rnc: str, status_id: int, created_by: int
    ) -> Institution:
        entity = Institution(
            rnc=rnc, name=name, status_id=status_id, created_by=created_by
        )

        status = self.session.get(InstitutionStatusModel, status_id)
        if status is None:
            raise InstitutionStatusNotFound()

        creator = self.session.get(UserProfileModel, created_by)
        if creator is None:
            raise UserProfileNotFound()

        model = self._entity_to_model(entity)
        self.session.add(model)
        self.session.flush()
        entity = self._model_to_entity(model)

        return entity

    def update(self, institution: Institution) -> Institution:
        model = self.session.get(InstitutionModel, institution.id)

        if model is not None:
            status = self.session.get(InstitutionStatusModel, institution.status_id)
            if status is None:
                raise InstitutionStatusNotFound()
            model.rnc = institution.rnc
            model.name = institution.name
            model.status = institution.status_id
            model.updated_by = institution.updated_by
            self.session.flush()
            return self._model_to_entity(model)
        else:
            raise InstitutionNotFound()

    def update_status(
        self, institution_id: int, status_id: int, updated_by: int
    ) -> Institution:
        model = self.session.get(InstitutionModel, institution_id)
        if model is None:
            raise InstitutionNotFound()

        status = self.session.get(InstitutionStatusModel, status_id)
        if status is None:
            raise InstitutionStatusNotFound()

        updater = self.session.get(UserProfileModel, updated_by)
        if updater is None:
            raise UserProfileNotFound()

        model.status = status_id
        model.updated_by = updated_by
        self.session.flush()
        return self._model_to_entity(model)

    def delete(self, institution_id: int) -> None:
        model = self.session.get(InstitutionModel, institution_id)

        if model is not None:
            self.session.delete(model)
        else:
            raise InstitutionNotFound()

    def _model_to_entity(self, model: InstitutionModel):
        return Institution(
            id=model.id,
            pid=model.pid,
            rnc=model.rnc,
            name=model.name,
            status_id=model.status,
            created_by=model.created_by,
            created_at=model.created_at,
            updated_by=model.updated_by,
            updated_at=model.updated_at,
        )

    def _entity_to_model(self, entity: Institution):
        return InstitutionModel(
            id=entity.id,
            pid=entity.pid,
            rnc=entity.rnc,
            name=entity.name,
            status=entity.status_id,
            created_by=entity.created_by,
            created_at=entity.created_at,
            updated_by=entity.updated_by,
            updated_at=entity.updated_at,
        )
