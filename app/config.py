"""ค่าตั้งต้นของระบบ ทุกค่าเปลี่ยนได้ด้วย environment variable"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'chilli_project.db'}")
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR.parent / "runs" / "finetune_01" / "best.pt"))
UPLOAD_DIR = BASE_DIR / "app" / "static" / "uploads"

# USE_MOCK_MODEL=1 -> ไม่ใช้โมเดลจริง สุ่มผลให้ ใช้ตอนทำหน้าเว็บโดยยังไม่ลง torch
USE_MOCK_MODEL = os.getenv("USE_MOCK_MODEL", "0") == "1"

# ถ้าตั้งค่านี้ ESP32 ต้องส่ง header X-API-Key มาด้วย
SENSOR_API_KEY = os.getenv("SENSOR_API_KEY", "")

ZONES = ["1"]
SENSOR_STALE_MINUTES = 120   # ข้อมูลเซนเซอร์เก่ากว่านี้จะไม่ใช้ประกอบคำแนะนำ
LOW_CONFIDENCE = 0.60
