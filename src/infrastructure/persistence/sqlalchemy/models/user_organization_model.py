from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .user_profile_model import UserProfileModel
    from .organization_model import OrganizationModel


class UserOrganizationModel(Base):
    __tablename__ = "UserOrganization"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("Organization.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    user: Mapped[UserProfileModel] = relationship(back_populates="organizations")
    organization: Mapped[OrganizationModel] = relationship(back_populates="users")
