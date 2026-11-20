from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True)
    zone = Column(String, index=True)
    temperature = Column(Float)      # °C
    humidity = Column(Float)         # % ความชื้นอากาศ
    soil_moisture = Column(Float)    # % ความชื้นดิน
    light = Column(Float)            # lux
    is_raining = Column(Integer, default=0)
    recorded_at = Column(DateTime, default=datetime.now, index=True)
