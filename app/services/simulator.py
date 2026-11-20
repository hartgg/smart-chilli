"""สร้างและบันทึกตัวอย่างปัจจุบันทุก 5 นาที ไม่มีการเติมอดีตที่ไม่ได้เปิดระบบ"""
import asyncio
import json
import logging
import math
from datetime import datetime, timezone, timedelta
from sqlalchemy.exc import IntegrityError
from app.database import SessionLocal
from app.models.environment_sample import EnvironmentSample
from app.services.sensor_context import iso

def record_current(db, now=None, zone="1"):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must include timezone")
    now = now.astimezone(timezone.utc).replace(tzinfo=None)
    # ไม่บันทึกเวลาในอดีต: รอบแรกใช้เวลาที่เริ่มจริง รอบต่อไปห่างอย่างน้อย 5 นาที
    last = db.query(EnvironmentSample).filter_by(device_id="simulator-v1", zone_id=zone).order_by(EnvironmentSample.measured_at.desc()).first()
    if last and now-last.measured_at < timedelta(minutes=5):
        return last
    timestamp = now.replace(tzinfo=timezone.utc).timestamp()
    phase = timestamp/3600
    temperature = round(29 + 3*math.sin(phase/4), 1)
    humidity = round(72-9*math.sin(phase/4)+math.sin(phase), 1)
    soil_index = round(58+5*math.sin(phase/7), 1)
    soil_raw = round(4095*(1-soil_index/100))
    row = EnvironmentSample(device_id="simulator-v1", zone_id=zone,
        measured_at=now, received_at=now, is_simulated=True,
        raw_json=json.dumps({"temperature":temperature,"humidity":humidity,"soil_adc":soil_raw}),
        temperature=temperature, humidity=humidity, soil_raw=soil_raw, soil_index=soil_index,
        calibration_version="simulated-formula-v1-not-field-calibration",
        quality_json=json.dumps({"status":"simulated","field_calibrated":False}))
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    return row

async def run_simulator():
    while True:
        try:
            def save():
                with SessionLocal() as db:
                    record_current(db)
            await asyncio.to_thread(save)
        except Exception:
            logging.exception("Sensor simulator failed to save")
        await asyncio.sleep(5)

def stored_snapshot(db, zone="1", mode="demo"):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    rows = db.query(EnvironmentSample).filter(
        EnvironmentSample.zone_id==zone,
        EnvironmentSample.is_simulated==(mode=="demo"),
        EnvironmentSample.measured_at<=now,
        EnvironmentSample.measured_at>=now-timedelta(hours=2),
    ).order_by(EnvironmentSample.measured_at).all()
    history = [{"id":r.id,"measured_at":iso(r.measured_at),"received_at":iso(r.received_at),
                "temperature":r.temperature,"humidity":r.humidity,"soil_index":r.soil_index,
                "is_simulated":r.is_simulated} for r in rows]
    return {"zone_id":zone,"mode":mode,"is_simulated":mode=="demo",
        "source":"stored_simulator" if mode=="demo" else "sensor",
        "server_time":iso(now),"sample_interval_seconds":300,
        "latest":history[-1] if history else None,"history":history,
        "stale":bool(rows and (now-rows[-1].measured_at).total_seconds()>600)}
