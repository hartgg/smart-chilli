"""สร้างข้อมูลเซนเซอร์ปลอม 48 ชั่วโมงย้อนหลัง x 3 โซน เพื่อให้กราฟมีข้อมูล

วิธีรัน (ที่โฟลเดอร์หลักของโปรเจกต์):  python scripts/seed_sensors.py
"""
import math
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import models  # noqa: E402,F401
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models.sensor import SensorReading  # noqa: E402

Base.metadata.create_all(bind=engine)
db = SessionLocal()
now = datetime.now()
for zone in ("1", "2", "3"):
    for i in range(48, -1, -1):
        t = now - timedelta(hours=i)
        wave = math.sin((t.hour - 6) / 24 * 2 * math.pi)       # เช้าเย็น/กลางวัน
        raining = 1 if random.random() < 0.08 else 0
        db.add(SensorReading(
            zone=zone,
            temperature=round(29 + 5 * wave + random.uniform(-.5, .5), 1),
            humidity=round(min(100, 72 - 15 * wave + random.uniform(-3, 3) + 10 * raining), 1),
            soil_moisture=round(55 + random.uniform(-6, 6) + 10 * raining, 1),
            light=round(max(0, 40000 * wave) if not raining else 8000, 0),
            is_raining=raining,
            recorded_at=t,
        ))
db.commit()
print("เพิ่มข้อมูลเซนเซอร์ปลอมเรียบร้อย")
