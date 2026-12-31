from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .role_model import RoleModel
    from .user_profile_model import UserProfileModel


class UserRoleModel(Base):
    __tablename__ = "UserRole"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("Role.id"), nullable=False)
    institution_id: Mapped[int | None] = mapped_column(
        ForeignKey("Institution.id"), nullable=True
    )
    role: Mapped[RoleModel] = relationship(back_populates="users")
    user: Mapped[UserProfileModel] = relationship(back_populates="role_assignments")
