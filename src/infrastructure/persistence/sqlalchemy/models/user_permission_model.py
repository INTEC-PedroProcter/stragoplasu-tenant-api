from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .user_profile_model import UserProfileModel
    from .permission_model import PermissionModel


class UserPermissionModel(Base):
    __tablename__ = "UserPermission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)
    permission_id: Mapped[int] = mapped_column(
        ForeignKey("Permission.id"), nullable=False
    )
    institution_id: Mapped[int | None] = mapped_column(
        ForeignKey("Institution.id"), nullable=True
    )
    user: Mapped[UserProfileModel] = relationship(
        back_populates="permission_assignments"
    )
    permission: Mapped[PermissionModel] = relationship(back_populates="users")
