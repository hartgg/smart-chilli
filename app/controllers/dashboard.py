"""Controller: หน้า Dashboard และหน้าประวัติ"""
from datetime import datetime

from fastapi import APIRouter, Depends, Request, HTTPException, Response
from app.services.simulator import stored_snapshot
from app.services.zones import zone_ids
from sqlalchemy.orm import Session

from app import config
from app.database import get_db
from app.models.diagnosis import Diagnosis
from app.models.sensor import SensorReading
from app.templating import templates

router = APIRouter()

@router.get("/api/environment")
def environment(response: Response, zone: str = "1", mode: str = "demo", db: Session = Depends(get_db)):
    if zone not in zone_ids(db) or mode not in ("demo", "live"):
        raise HTTPException(400, "โซนหรือโหมดไม่ถูกต้อง")
    response.headers["Cache-Control"] = "no-store"
    return stored_snapshot(db, zone, mode)


@router.get("/")
def dashboard(request: Request, zone: str = "1", db: Session = Depends(get_db)):
    if zone not in config.ZONES:
        zone = config.ZONES[0]

    q = db.query(SensorReading).filter_by(zone=zone)
    latest = q.order_by(SensorReading.recorded_at.desc()).first()
    history = q.order_by(SensorReading.recorded_at.desc()).limit(48).all()[::-1]
    diagnoses = db.query(Diagnosis).filter_by(zone=zone).order_by(Diagnosis.uploaded_at.desc()).limit(5).all()

    age_min = None
    if latest:
        age_min = int((datetime.now() - latest.recorded_at).total_seconds() // 60)

    chart = {
        "labels": [h.recorded_at.strftime("%d/%m %H:%M") for h in history],
        "temp": [h.temperature for h in history],
        "humidity": [h.humidity for h in history],
        "soil": [h.soil_moisture for h in history],
    }
    return templates.TemplateResponse(request, "dashboard.html", {
        "active": "dashboard", "zone": zone, "zones": config.ZONES,
        "latest": latest, "age_min": age_min,
        "diagnoses": diagnoses, "chart": chart,
    })


@router.get("/history")
def history(request: Request, db: Session = Depends(get_db)):
    rows = db.query(Diagnosis).order_by(Diagnosis.uploaded_at.desc()).limit(100).all()
    return templates.TemplateResponse(request, "history.html", {"active": "history", "rows": rows})
