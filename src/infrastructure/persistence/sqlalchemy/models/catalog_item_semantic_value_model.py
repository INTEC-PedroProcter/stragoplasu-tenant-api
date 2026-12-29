from uuid import UUID as uuid
from datetime import datetime
from sqlalchemy import String, Integer, Boolean, UUID, ForeignKey, DateTime
from sqlalchemy.orm import mapped_column, Mapped
from domain.helpers.get_utc_datetime import get_utc_now
from infrastructure.databases.sqlalchemy import Base


class CatalogItemSemanticValueModel(Base):
    __tablename__ = "CatalogItemSemanticValue"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, nullable=False
    )
    pid: Mapped[uuid] = mapped_column(UUID, unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(127), nullable=False)
    name: Mapped[str] = mapped_column(String(127), nullable=False)
    description: Mapped[str | None] = mapped_column(String(511), nullable=True)
    catalog_type_id: Mapped[int] = mapped_column(
        ForeignKey("CatalogType.id"), nullable=False
    )