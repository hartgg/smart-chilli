import asyncio
import os
from contextlib import asynccontextmanager, suppress
from app.services.simulator import run_simulator
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import config
from app.controllers import dashboard, diagnosis, sensor_api
from app.database import Base, engine
from app import models  # noqa: F401  (ให้ SQLAlchemy รู้จักตารางก่อน create_all)

config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(run_simulator()) if os.getenv("ENABLE_SIMULATOR", "1") == "1" else None
    try:
        yield
    finally:
        if task:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task

app = FastAPI(title="Smart Chilli Leaf Disease Detection", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(config.BASE_DIR / "app" / "static")), name="static")
app.include_router(dashboard.router)
app.include_router(diagnosis.router)
# ยังไม่เปิด API เซนเซอร์เดิมจนกว่าจะเพิ่มเวลาวัด แหล่งข้อมูลจำลอง และการสอบเทียบ
