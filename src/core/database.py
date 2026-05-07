from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.core.base import Base
from src.core.config import settings


def _engine_kwargs() -> dict:
    if "sqlite" in settings.database_url:
        # SQLite doesn't support concurrent writes from multiple threads
        return {"connect_args": {"check_same_thread": False}}
    return {}


engine = create_engine(settings.database_url, **_engine_kwargs())
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    import src.models  # noqa: F401 — registers all ORM models with Base.metadata
    Base.metadata.create_all(bind=engine)
