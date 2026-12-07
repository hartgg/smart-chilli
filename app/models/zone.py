from sqlalchemy import Column, String
from app.database import Base

class Zone(Base):
    __tablename__ = "zones"
    id = Column(String(40), primary_key=True)
