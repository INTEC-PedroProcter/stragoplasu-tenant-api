from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .role_model import RoleModel
    from .permission_model import PermissionModel


class RolePermissionModel(Base):
    __tablename__ = "RolePermission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("Role.id"), nullable=False)
    permission_id: Mapped[int] = mapped_column(
        ForeignKey("Permission.id"), nullable=False
    )
    role: Mapped[RoleModel] = relationship(back_populates="permissions")
    permission: Mapped[PermissionModel] = relationship(back_populates="roles")
