from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from infrastructure.databases.sqlalchemy import Base


class UserRoleModel(Base):
    __tablename__ = "UserRole"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("Role.id"), nullable=False)
    institution_id: Mapped[int] = mapped_column(
        ForeignKey("Institution.id"), nullable=True
    )
