from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from infrastructure.config.env import DATABASE_STRING

engine = create_engine(DATABASE_STRING)  # type: ignore
SessionLocal = sessionmaker(engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass
