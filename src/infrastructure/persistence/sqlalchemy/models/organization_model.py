from __future__ import annotations
from typing import TYPE_CHECKING, List
from datetime import datetime
from uuid import UUID as uuid
from sqlalchemy import Boolean, Integer, UUID, DateTime, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .institution_model import InstitutionModel
    from .user_profile_model import UserProfileModel
    from .user_organization_model import UserOrganizationModel


class OrganizationModel(Base):
    __tablename__ = "Organization"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pid: Mapped[uuid] = mapped_column(UUID, unique=True, nullable=False)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("Institution.id"), nullable=False
    )
    parent_organization_id: Mapped[int] = mapped_column(
        ForeignKey("Organization.id"), nullable=True
    )

    code: Mapped[str] = mapped_column(String(127), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    type_id: Mapped[int] = mapped_column(
        ForeignKey("InstitutionType.id"), nullable=False
    )

    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=get_utc_now)
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=True
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=get_utc_now, onupdate=get_utc_now
    )
    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=True
    )
    institution: Mapped[InstitutionModel] = relationship(back_populates="organizations")
    users: Mapped[List[UserOrganizationModel]] = relationship(
        back_populates="organization"
    )
