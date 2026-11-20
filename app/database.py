from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import declarative_base, sessionmaker

from app import config

_args = {"check_same_thread": False} if config.DATABASE_URL.startswith("sqlite") else {}
_url = config.DATABASE_URL
if _url.startswith("postgres://"):
    _url = _url.replace("postgres://", "postgresql+psycopg://", 1)
elif _url.startswith("postgresql://"):
    _url = _url.replace("postgresql://", "postgresql+psycopg://", 1)
engine = create_engine(_url, connect_args=_args, pool_pre_ping=True,
                       **({"pool_size": 2, "max_overflow": 0} if not _url.startswith("sqlite") else {}))
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base(metadata=MetaData(schema=config.DATABASE_SCHEMA))


def get_db():
    """dependency: เปิด session ต่อ 1 request แล้วปิดให้อัตโนมัติ"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
