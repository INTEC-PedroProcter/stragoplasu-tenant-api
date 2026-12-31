from __future__ import annotations
from typing import List, TYPE_CHECKING
from sqlalchemy import Integer, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .role_permission_model import RolePermissionModel
    from .user_role_model import UserRoleModel


class RoleModel(Base):
    __tablename__ = "Role"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(127), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(511), nullable=True)
    is_global: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    permissions: Mapped[List[RolePermissionModel]] = relationship(back_populates="role")
    users: Mapped[List[UserRoleModel]] = relationship(back_populates="role")
