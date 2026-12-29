from datetime import datetime
from uuid import UUID as uuid
from sqlalchemy import String, Integer, UUID, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import mapped_column, Mapped
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base


class FileModel(Base):
    __tablename__ = "File"

    name: Mapped[str] = mapped_column(String, nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    extension: Mapped[str] = mapped_column(String, nullable=False)
    storage_reference: Mapped[str] = mapped_column(String, nullable=False)
    external_url: Mapped[str] = mapped_column(String, nullable=False)
    created_by: Mapped[int] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=False
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, nullable=False, autoincrement=True
    )
    pid: Mapped[uuid] = mapped_column(UUID, nullable=False, unique=True)
    institution_id: Mapped[int | None] = mapped_column(
        ForeignKey("Institution.id"), nullable=True
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=get_utc_now
    )
    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=True
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, default=get_utc_now, onupdate=get_utc_now
    )
