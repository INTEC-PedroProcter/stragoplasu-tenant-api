from __future__ import annotations
from typing import List, TYPE_CHECKING
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .role_permission_model import RolePermissionModel
    from .user_permission_model import UserPermissionModel


class PermissionModel(Base):
    __tablename__ = "Permission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(127), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(511), nullable=True)
    roles: Mapped[List[RolePermissionModel]] = relationship(back_populates="permission")
    users: Mapped[List[UserPermissionModel]] = relationship(back_populates="permission")
