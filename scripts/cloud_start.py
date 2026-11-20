"""ตั้งค่า cloud โดยไม่พิมพ์ secret ลง log และไม่ใช้ฐานข้อมูลชั่วคราวแทนเมื่อขัดข้อง"""
import hashlib
import json
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import config

def prepare():
    required = ("DATABASE_URL", "SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY")
    if any(not os.getenv(k) for k in required):
        raise RuntimeError("Set DATABASE_URL, SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in Render")
    if not config.DATABASE_URL.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
        raise RuntimeError("Cloud deployment requires PostgreSQL")
    if "sslmode=require" not in config.DATABASE_URL:
        raise RuntimeError("Add sslmode=require to the database connection string")
    if config.DATABASE_SCHEMA != "smart_chilli":
        raise RuntimeError("Cloud database schema must be smart_chilli")
    from app.database import engine
    from sqlalchemy import text
    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS smart_chilli"))
        connection.execute(text("REVOKE ALL ON SCHEMA smart_chilli FROM PUBLIC, anon, authenticated"))
    from app.services.object_storage import headers, object_url
    import httpx
    metadata=json.loads((config.BASE_DIR/"deploy"/"model-metadata.json").read_text())
    with httpx.stream("GET",object_url(config.MODEL_OBJECT),headers=headers(),timeout=90) as response:
        if response.status_code != 200:
            raise RuntimeError("Upload models/mobilenetv2.onnx to the private bucket first")
        size=0
        with config.ONNX_PATH.open("wb") as output:
            for chunk in response.iter_bytes():
                size+=len(chunk)
                if size>30_000_000:
                    raise RuntimeError("Unexpected model size")
                output.write(chunk)
    if hashlib.sha256(config.ONNX_PATH.read_bytes()).hexdigest()!=metadata["onnx_sha256"]:
        raise RuntimeError("Uploaded model checksum does not match this deployment")
    from app.services.onnx_inference import load
    load()

if __name__=="__main__":
    prepare()
    import uvicorn
    uvicorn.run("app.main:app",host="0.0.0.0",port=int(os.getenv("PORT","10000")),workers=1)
