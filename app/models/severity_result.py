from sqlalchemy import Column,Integer,Text,ForeignKey
from app.database import Base
from app import config
class SeverityResult(Base):
    __tablename__='severity_results'
    diagnosis_id=Column(Integer,ForeignKey((config.DATABASE_SCHEMA+'.' if config.DATABASE_SCHEMA else '')+'diagnoses.id'),primary_key=True)
    payload=Column(Text,nullable=False)
