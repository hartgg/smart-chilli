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

# ออนไลน์ใช้ PostgreSQL + private Storage; ค่าเหล่านี้ตั้งใน Render Environment เท่านั้น
DATABASE_SCHEMA = os.getenv("DATABASE_SCHEMA") or None
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "leaf-images")
INFERENCE_BACKEND = os.getenv("INFERENCE_BACKEND", "torch")
ONNX_PATH = Path(os.getenv("ONNX_PATH", "/tmp/chilli-model.onnx"))
MODEL_OBJECT = os.getenv("MODEL_OBJECT", "models/mobilenetv2.onnx")
