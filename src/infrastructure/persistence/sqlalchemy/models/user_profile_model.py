from __future__ import annotations
from typing import TYPE_CHECKING, List
from datetime import datetime
from uuid import UUID as uuid
from sqlalchemy import Integer, Boolean, UUID, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .user_role_model import UserRoleModel
    from .user_permission_model import UserPermissionModel
    from .user_organization_model import UserOrganizationModel


class UserProfileModel(Base):
    __tablename__ = "UserProfile"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pid: Mapped[uuid] = mapped_column(UUID, unique=True, nullable=False)
    keycloak_user_id: Mapped[uuid] = mapped_column(UUID, nullable=False)
    first_name: Mapped[str] = mapped_column(String, nullable=False, default="")
    last_name: Mapped[str] = mapped_column(String, nullable=False, default="")
    email: Mapped[str] = mapped_column(String, nullable=False, default="")
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=get_utc_now)
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=get_utc_now, onupdate=get_utc_now
    )
    updated_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    role_assignments: Mapped[List[UserRoleModel]] = relationship(back_populates="user")
    permission_assignments: Mapped[List[UserPermissionModel]] = relationship(
        back_populates="user"
    )
    organizations: Mapped[List[UserOrganizationModel]] = relationship(
        back_populates="user"
    )
