from __future__ import annotations
from typing import TYPE_CHECKING, List
from datetime import datetime
from uuid import UUID as uuid
from sqlalchemy import Integer, UUID, DateTime, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base

if TYPE_CHECKING:
    from .organization_model import OrganizationModel


class InstitutionModel(Base):
    __tablename__ = "Institution"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pid: Mapped[uuid] = mapped_column(UUID, unique=True, nullable=False)

    rnc: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    status: Mapped[int] = mapped_column(
        ForeignKey("InstitutionStatus.id"), nullable=True
    )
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
    organizations: Mapped[List[OrganizationModel]] = relationship(
        back_populates="institution"
    )
