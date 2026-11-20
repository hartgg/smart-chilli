"""ตารางใหม่ แยกจากตัวอย่างเซนเซอร์เก่า ไม่แก้หรือลบข้อมูลเดิม"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, UniqueConstraint
from app.database import Base

class EnvironmentSample(Base):
    __tablename__ = "environment_samples"
    __table_args__ = (UniqueConstraint("device_id", "zone_id", "measured_at", name="uq_environment_sample"),)
    id = Column(Integer, primary_key=True)
    device_id = Column(String(80), nullable=False)
    zone_id = Column(String(40), nullable=False, index=True)
    measured_at = Column(DateTime, nullable=False, index=True)  # UTC
    received_at = Column(DateTime, nullable=False)  # UTC
    is_simulated = Column(Boolean, nullable=False, index=True)
    raw_json = Column(Text, nullable=False)
    temperature = Column(Float)  # deg C; simulated, not calibrated physical measurement
    humidity = Column(Float)  # % RH
    soil_raw = Column(Float)  # ADC count
    soil_index = Column(Float)  # 0..100 demo index, not VWC
    calibration_version = Column(String(80), nullable=False)
    quality_json = Column(Text, nullable=False)
