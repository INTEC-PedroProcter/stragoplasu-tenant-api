from uuid import UUID
from sqlalchemy.orm import Session
from domain.entities.user_profile import UserProfile
from domain.repositories import UserProfileRepository
from infrastructure.persistence.sqlalchemy.models import UserProfileModel


class SQLAlchemyUserProfileRepository(UserProfileRepository):
    def __init__(self, session: Session):
        self.session = session

    def list(self) -> list[UserProfile]:
        models = self.session.query(UserProfileModel).all()
        return [self._model_to_entity(model) for model in models]

    def get_by_id(self, id: int) -> UserProfile:
        model = self.session.get(UserProfileModel, id)
        if model:
            return self._model_to_entity(model)
        else:
            raise ValueError(f"UserProfile with id {id} not found.")

    def get_by_pid(self, pid: UUID) -> UserProfile:
        model = self.session.query(UserProfileModel).filter_by(pid=pid).first()
        if model:
            return self._model_to_entity(model)
        else:
            raise ValueError(f"UserProfile with pid {pid} not found.")

    def create(self, user_profile: UserProfile) -> UserProfile:
        model = self._entity_to_model(user_profile)
        self.session.add(model)
        return self._model_to_entity(model)

    def update(self, user_profile: UserProfile) -> UserProfile:
        model = self.session.query(UserProfileModel).get(user_profile.id)
        if model:
            model.keycloak_user_id = user_profile.keycloak_user_id
            model.is_enabled = user_profile.is_enabled
            model.updated_at = user_profile.updated_at
            model.updated_by = user_profile.updated_by
            return self._model_to_entity(model)
        else:
            raise ValueError(f"UserProfile with id {user_profile.id} not found.")

    def disable(self, user_profile_id: int) -> None:
        model = self.session.query(UserProfileModel).get(user_profile_id)
        if model is not None:
            model.is_enabled = False
        else:
            raise ValueError(f"UserProfile with id {user_profile_id} not found.")

    def delete(self, user_profile_id: int) -> None:
        model = self.session.query(UserProfileModel).get(user_profile_id)
        if model is not None:
            self.session.delete(model)
        else:
            raise ValueError(f"UserProfile with id {user_profile_id} not found.")

    def _model_to_entity(self, model: UserProfileModel):
        return UserProfile(
            id=model.id,
            pid=model.pid,
            keycloak_user_id=model.keycloak_user_id,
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
            is_enabled=entity.is_enabled,
            created_at=entity.created_at,
            created_by=entity.created_by,
            updated_at=entity.updated_at,
            updated_by=entity.updated_by,
        )
