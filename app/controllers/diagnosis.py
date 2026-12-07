"""Controller: ถ่ายภาพ -> วินิจฉัย -> แสดงผล

Controller ทำหน้าที่ "ประสานงาน" เท่านั้น:
  รับ request -> เรียก service/model -> ส่งข้อมูลให้ view
"""
import io
import json
import uuid
import logging
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from PIL import Image, ImageOps
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app import config
from app.database import get_db
from app.models.diagnosis import Diagnosis
from app.models.sensor import SensorReading
from app.models.severity_result import SeverityResult
from app.services import severity, disease_watch
from app.services import inference, recommendation, object_storage
from app.services.sensor_context import match_context
from app.templating import templates

from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from app.models.zone import Zone
from app.services.zones import zone_ids

router = APIRouter()

class ZoneInput(BaseModel):
    name: str = Field(min_length=1, max_length=40)

@router.post("/api/zones", status_code=201)
def create_zone(payload: ZoneInput, db: Session = Depends(get_db)):
    name = payload.name.strip()
    if not name or any(not (c.isalnum() or c in " _-" or "\u0e00" <= c <= "\u0e7f") for c in name):
        raise HTTPException(400, "ใช้ชื่อโซนเป็นตัวอักษร ตัวเลข ช่องว่าง ขีดกลาง หรือขีดล่าง")
    if name in zone_ids(db):
        raise HTTPException(409, "มีโซนนี้แล้ว")
    db.add(Zone(id=name))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "มีโซนนี้แล้ว")
    return {"zone": name}



@router.get("/diagnose")
def diagnose_page(request: Request):
    return templates.TemplateResponse(request, "diagnose.html", {
        "active": "diagnose", "zones": config.ZONES,
    })


@router.post("/api/diagnoses")
@router.post("/diagnose")
async def diagnose(request: Request, image: UploadFile = File(...), zone: str = Form("1"),
                   captured_at: str = Form(""), plant_id: str = Form(""),
                   leaf_id: str = Form(""), image_source: str = Form("dataset"),
                   sensor_mode: str = Form("none"),
                   db: Session = Depends(get_db)):
    if zone not in zone_ids(db):
        raise HTTPException(400, "ไม่พบโซนนี้")
    if image_source not in ("camera", "field", "dataset"):
        raise HTTPException(400, "แหล่งที่มาของภาพไม่ถูกต้อง")
    if len(plant_id) > 80 or len(leaf_id) > 80:
        raise HTTPException(400, "รหัสต้องไม่เกิน 80 ตัวอักษร")
    if sensor_mode not in ("none", "demo", "live"):
        raise HTTPException(400, "โหมดเซนเซอร์ไม่ถูกต้อง")
    taken = None
    if captured_at:
        try:
            taken = datetime.fromisoformat(captured_at.replace("Z", "+00:00"))
            if taken.tzinfo is None:
                raise ValueError()
            taken = taken.astimezone(timezone.utc).replace(tzinfo=None)
            if taken > datetime.utcnow() + timedelta(minutes=2):
                raise ValueError()
        except ValueError:
            raise HTTPException(400, "เวลาถ่ายต้องมีเขตเวลาและไม่อยู่ในอนาคต")
    if image_source == "camera" and taken is None:
        raise HTTPException(400, "ภาพจากกล้องต้องมีเวลาถ่าย")

    # 1) ตรวจว่าเป็นภาพจริง แล้วย่อเก็บเป็น JPEG
    limit_mb = 4 if config.INFERENCE_BACKEND == "onnx" else 20
    raw = await image.read(limit_mb * 1024 * 1024 + 1)
    if len(raw) > limit_mb * 1024 * 1024:
        raise HTTPException(413, f"ภาพที่ส่งเข้า API ต้องไม่เกิน {limit_mb} MB")
    try:
        with Image.open(io.BytesIO(raw)) as source:
            if source.width * source.height > (12_000_000 if config.INFERENCE_BACKEND == "onnx" else 25_000_000):
                raise ValueError()
            img = ImageOps.exif_transpose(source).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="ไฟล์ภาพไม่ถูกต้อง")
    img.thumbnail((1280, 1280))
    name = f"{uuid.uuid4().hex}.jpg"
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    path = config.UPLOAD_DIR / name
    img.save(path, "JPEG", quality=88)

    # 2) รันโมเดล (ใน thread แยก เพื่อไม่ให้เว็บค้างระหว่างประมวลผล)
    try:
        res = await run_in_threadpool(inference.predict, path)
    except Exception:
        path.unlink(missing_ok=True)
        raise HTTPException(503, "โหลดหรือประมวลผลโมเดลไม่สำเร็จ กรุณาตรวจไฟล์โมเดล")

    try:
        severity_payload = await run_in_threadpool(severity.assess, path, res['label'], res['confidence'])
    except Exception:
        logging.exception('Severity inference unavailable')
        severity_payload = {'status':'unavailable','experimental':True,'message':'ประเมินพื้นที่อาการไม่สำเร็จ ผลจำแนกโรคยังแสดงได้'}

    # จับคู่บริบทก่อนเวลาถ่าย โดยไม่เปลี่ยนผลโมเดลภาพ
    tips = recommendation.build(res["label"], res["confidence"], None)
    context = match_context(db, zone, taken, image_source, sensor_mode)
    severity_payload['weather_watch'] = disease_watch.screen(res['label'], res['confidence'], context)
    sensor_json = json.dumps(context) if sensor_mode != "none" else None

    # 4) บันทึกลง DB (เวลาถ่ายบันทึกอัตโนมัติ) แล้วไปหน้าผลลัพธ์
    object_name = None
    if config.STORAGE_BACKEND == "supabase":
        try:
            object_name = await run_in_threadpool(object_storage.upload_image, path)
        except Exception:
            path.unlink(missing_ok=True)
            raise HTTPException(503, "เก็บภาพบนเซิร์ฟเวอร์ไม่สำเร็จ กรุณาลองใหม่")
    row = Diagnosis(
        image_url=("supabase://" + object_name) if object_name else f"/static/uploads/{name}", zone=zone,
        disease=res["label"], confidence=res["confidence"],
        probs_json=json.dumps(res["probs"]), sensor_json=sensor_json,
        recommendation="\n".join(tips),
        captured_at=taken, plant_id=plant_id.strip() or None,
        leaf_id=leaf_id.strip() or None, image_source=image_source,
        model_version=res["model_version"],
    )
    db.add(row)
    try:
        db.flush()
        db.add(SeverityResult(diagnosis_id=row.id, payload=json.dumps(severity_payload)))
        db.commit()
    except Exception:
        db.rollback()
        if object_name:
            try:
                await run_in_threadpool(object_storage.delete_object, object_name)
            except Exception:
                logging.error("Could not remove orphan upload after DB failure")
        path.unlink(missing_ok=True)
        raise HTTPException(503, "บันทึกผลไม่สำเร็จ กรุณาลองใหม่")
    if object_name:
        path.unlink(missing_ok=True)
    if request.url.path.startswith("/api/"):
        return {**serialize(row), "severity":severity_payload}
    return RedirectResponse(f"/result/{row.id}", status_code=303)


@router.get("/result/{diagnosis_id}")
def result(diagnosis_id: int, request: Request, db: Session = Depends(get_db)):
    row = db.get(Diagnosis, diagnosis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="ไม่พบผลวินิจฉัย")
    probs = sorted(json.loads(row.probs_json or "{}").items(), key=lambda kv: -kv[1])
    return templates.TemplateResponse(request, "result.html", {
        "active": "diagnose", "d": row, "probs": probs,
        "tips": (row.recommendation or "").split("\n"),
        "sensor": json.loads(row.sensor_json) if row.sensor_json else None,
    })


def serialize(row):
    def utc(value):
        return value.replace(tzinfo=timezone.utc).isoformat() if value else None
    return {"id": row.id, "image_url": f"/api/diagnoses/{row.id}/image" if row.image_url.startswith("supabase://") else row.image_url, "zone": row.zone,
            "disease": row.disease, "confidence": row.confidence,
            "probs": json.loads(row.probs_json or "{}"),
            "captured_at": utc(row.captured_at), "uploaded_at": utc(row.uploaded_at),
            "image_source": row.image_source, "model_version": row.model_version,
            "sensor_context": json.loads(row.sensor_json) if row.sensor_json else None,
            "tips": (row.recommendation or "").split("\n")}

@router.get("/api/zones")
def list_zones(db: Session = Depends(get_db)):
    return zone_ids(db)


@router.get("/api/diagnoses")
def list_diagnoses(zone: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Diagnosis)
    if zone is not None:
        query = query.filter(Diagnosis.zone == zone)
    return [serialize(row) for row in query.order_by(Diagnosis.uploaded_at.desc()).limit(100).all()]

@router.get("/api/diagnoses/{diagnosis_id}")
def get_diagnosis(diagnosis_id: int, db: Session = Depends(get_db)):
    row = db.get(Diagnosis, diagnosis_id)
    if row is None:
        raise HTTPException(404, "ไม่พบผลวิเคราะห์")
    saved = db.get(SeverityResult, diagnosis_id)
    return {**serialize(row), "severity": json.loads(saved.payload) if saved else None}


@router.get("/api/diagnoses/{diagnosis_id}/image")
def stored_image(diagnosis_id: int, db: Session = Depends(get_db)):
    row = db.get(Diagnosis, diagnosis_id)
    if row is None:
        raise HTTPException(404, "ไม่พบภาพ")
    if not row.image_url.startswith("supabase://"):
        return RedirectResponse(row.image_url)
    try:
        url = object_storage.signed_image(row.image_url[len("supabase://"):])
    except Exception:
        raise HTTPException(503, "โหลดภาพไม่สำเร็จ")
    return RedirectResponse(url, headers={"Cache-Control":"no-store"})
