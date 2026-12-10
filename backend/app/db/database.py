from typing import Generator, Tuple
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.base import Base


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    with engine.begin() as conn:
        if conn.dialect.name == "postgresql":
            conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
            conn.execute(text('CREATE EXTENSION IF NOT EXISTS "postgis"'))
    Base.metadata.create_all(bind=engine)


def check_db_and_postgis(db: Session) -> Tuple[bool, str]:
    db.execute(text("SELECT 1"))
    dialect = db.bind.dialect.name if db.bind else "unknown"
    if dialect == "postgresql":
        version = db.execute(text("SELECT PostGIS_Version()")).scalar()
        return True, f"PostGIS {version}"
    return True, f"SQLite fallback ({dialect})"
