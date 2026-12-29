from typing import List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.repositories import FileRepository
from domain.entities import FileMetadata
from application.exceptions import (
    InstitutionNotFound,
    FileMetadataNotFound,
    UserProfileNotFound,
)
from infrastructure.persistence.sqlalchemy.models import (
    InstitutionModel,
    FileModel,
    UserProfileModel,
)


class SQLAlchemyFileRepository(FileRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> List[FileMetadata]:
        stmt = select(FileModel)
        models = self.session.scalars(stmt)
        return [self._model_to_entity(m) for m in models]

    def get_by_id(self, id: int) -> FileMetadata:
        model = self.session.get(FileModel, id)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise FileMetadataNotFound(f"File ({id}) not found.")

    def get_by_pid(self, pid: UUID) -> FileMetadata:
        stmt = select(FileModel).where(FileModel.pid == pid)
        model = self.session.scalar(stmt)

        if model is not None:
            return self._model_to_entity(model)
        else:
            raise FileMetadataNotFound(f"File ({pid}) not found.")

    def create(
        self,
        name: str,
        size: int,
        extension: str,
        storage_reference: str,
        external_url: str,
        created_by: int,
        institution_id: int | None,
    ) -> FileMetadata:
        institution = self.session.get(InstitutionModel, institution_id)
        if institution_id is not None and institution is None:
            raise InstitutionNotFound(f"Institution ({institution_id}) not found.")

        creator = self.session.get(UserProfileModel, created_by)
        if creator is None:
            raise UserProfileNotFound(f"User Profile ({created_by}) not found.")

        entity = FileMetadata(
            name=name,
            size=size,
            extension=extension,
            storage_reference=storage_reference,
            external_url=external_url,
            created_by=created_by,
            institution_id=institution_id,
        )

        model = self._entity_to_model(entity)
        self.session.add(model)
        self.session.flush()
        entity = self._model_to_entity(model)

        return entity

    def update(self, file_metadata: FileMetadata) -> FileMetadata:
        model = self.session.get(FileModel, FileMetadata.id)

        if model is not None:
            model.name = file_metadata.name
            model.size = file_metadata.size
            model.extension = file_metadata.extension
            model.storage_reference = file_metadata.storage_reference
            model.external_url = file_metadata.external_url
            model.institution_id = file_metadata.institution_id
            model.is_enabled = file_metadata.is_enabled
            model.updated_by = file_metadata.updated_by
            self.session.flush()
            return self._model_to_entity(model)
        else:
            raise FileMetadataNotFound(f"File ({file_metadata.id}) not found.")

    def disable(self, file_id: int) -> None:
        model = self.session.get(FileModel, file_id)

        if model is not None:
            model.is_enabled = False
            self.session.flush()
        else:
            raise FileMetadataNotFound(f"File ({file_id}) not found.")

    def delete(self, file_id: int) -> None:
        model = self.session.get(FileModel, file_id)

        if model is not None:
            self.session.delete(model)
        else:
            raise FileMetadataNotFound(f"File ({file_id}) not found.")

    def _model_to_entity(self, model: FileModel):
        return FileMetadata(
            name=model.name,
            size=model.size,
            extension=model.extension,
            storage_reference=model.storage_reference,
            external_url=model.external_url,
            created_by=model.created_by,
            id=model.id,
            pid=model.pid,
            institution_id=model.institution_id,
            is_enabled=model.is_enabled,
            created_at=model.created_at,
            updated_by=model.updated_by,
            updated_at=model.created_at,
        )

    def _entity_to_model(self, entity: FileMetadata):
        return FileModel(
            name=entity.name,
            size=entity.size,
            extension=entity.extension,
            storage_reference=entity.storage_reference,
            external_url=entity.external_url,
            created_by=entity.created_by,
            id=entity.id,
            pid=entity.pid,
            institution_id=entity.institution_id,
            is_enabled=entity.is_enabled,
            created_at=entity.created_at,
            updated_by=entity.updated_by,
            updated_at=entity.created_at,
        )
