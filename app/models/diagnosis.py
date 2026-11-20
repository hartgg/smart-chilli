from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True)
    image_url = Column(String)               # เช่น /static/uploads/xxxx.jpg
    zone = Column(String, index=True)
    disease = Column(String)                 # ชื่อ class จากโมเดล เช่น anthracnose
    confidence = Column(Float)               # 0-1
    probs_json = Column(Text)                # ความน่าจะเป็นทุก class
    sensor_json = Column(Text)               # ค่าเซนเซอร์ ณ ตอนถ่าย (เก็บไว้ทำ multimodal ภายหลัง)
    recommendation = Column(Text)            # แต่ละบรรทัด = 1 ข้อแนะนำ
    # เวลาในตารางนี้เก็บเป็น UTC; ภาพอัปโหลดที่ไม่ทราบเวลาถ่ายให้เป็น NULL
    captured_at = Column(DateTime, nullable=True, index=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, index=True)
    plant_id = Column(String(80))
    leaf_id = Column(String(80))
    image_source = Column(String(30))
    model_version = Column(String(120))
