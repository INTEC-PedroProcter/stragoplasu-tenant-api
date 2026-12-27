from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from infrastructure.databases.sqlalchemy import Base


class OrganizationTypeModel(Base):
    __tablename__ = "OrganizationType"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(127), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(511), nullable=True)
