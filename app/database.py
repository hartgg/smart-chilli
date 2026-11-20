from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app import config

_args = {"check_same_thread": False} if config.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(config.DATABASE_URL, connect_args=_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


def get_db():
    """dependency: เปิด session ต่อ 1 request แล้วปิดให้อัตโนมัติ"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
