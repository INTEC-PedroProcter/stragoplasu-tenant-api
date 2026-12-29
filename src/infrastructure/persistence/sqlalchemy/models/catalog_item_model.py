from uuid import UUID as uuid
from datetime import datetime
from sqlalchemy import String, Integer, Boolean, UUID, ForeignKey, DateTime
from sqlalchemy.orm import mapped_column, Mapped
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base


class CatalogItemModel(Base):
    __tablename__ = "CatalogItem"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, nullable=False
    )
    pid: Mapped[uuid] = mapped_column(UUID, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(127), nullable=False)
    description: Mapped[str | None] = mapped_column(String(511), nullable=True)
    catalog_id: Mapped[int] = mapped_column(ForeignKey("Catalog.id"), nullable=False)
    catalog_type_id: Mapped[int] = mapped_column(
        ForeignKey("CatalogType.id"), nullable=False
    )
    semantic_value_id: Mapped[int] = mapped_column(
        ForeignKey("CatalogItemSemanticValue.id"), nullable=False
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by: Mapped[int] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=get_utc_now)
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=get_utc_now, onupdate=get_utc_now
    )
    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("UserProfile.id"), nullable=True
    )
