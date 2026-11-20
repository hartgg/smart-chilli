"""จับคู่ข้อมูลก่อนเวลาถ่ายเท่านั้น ไม่เปลี่ยนผล MobileNetV2"""
import math
from datetime import datetime, timedelta, timezone
from statistics import mean
from app.models.environment_sample import EnvironmentSample

LIMITS = {"temperature": (-10, 60), "humidity": (0, 100), "soil_index": (0, 100)}
def iso(value):
    return value.replace(tzinfo=timezone.utc).isoformat() if value else None

def match_context(db, zone, captured_at, image_source, mode="none"):
    result = {"version": "window30-v1", "zone_id": zone, "mode": mode,
              "is_simulated": mode == "demo", "used_by_model": False,
              "window_minutes": 30, "expected_bins": 6, "required_bins": 5,
              "status": "unavailable", "reason": None, "features": {}, "sample_ids": []}
    if image_source == "dataset":
        result["reason"] = "dataset_image"
        return result
    if not captured_at:
        result["reason"] = "unknown_capture_time"
        return result
    if mode == "none":
        result["reason"] = "not_requested"
        return result
    start = captured_at - timedelta(minutes=30)
    result.update(window_start=iso(start), window_end=iso(captured_at))
    rows = db.query(EnvironmentSample).filter(
        EnvironmentSample.zone_id == zone,
        EnvironmentSample.is_simulated == (mode == "demo"),
        EnvironmentSample.measured_at > start,
        EnvironmentSample.measured_at <= captured_at,
    ).order_by(EnvironmentSample.measured_at, EnvironmentSample.id).all()
    # แต่ละช่วง 5 นาทีเลือกเพียงค่าล่าสุด ป้องกันข้อมูลถี่/ซ้ำทำให้ coverage สูงเกินจริง
    bins = {}
    for row in rows:
        slot = min(5, int((captured_at-row.measured_at).total_seconds() // 300))
        bins[slot] = row
    selected = list(bins.values())
    result["sample_ids"] = [r.id for r in selected]
    complete = True
    for key, (lo, hi) in LIMITS.items():
        valid = [r for r in selected if getattr(r, key) is not None
                 and math.isfinite(getattr(r, key)) and lo <= getattr(r, key) <= hi]
        values = [getattr(r, key) for r in valid]
        age = (captured_at-max(r.measured_at for r in valid)).total_seconds()/60 if valid else None
        usable = len(values) >= 5 and age is not None and age <= 10
        complete = complete and usable
        result["features"][key] = {"mean": round(mean(values), 2) if values else None,
            "min": min(values) if values else None, "max": max(values) if values else None,
            "valid_bins": len(values), "latest_age_minutes": age, "usable": usable}
    result["status"] = "ready" if complete else "insufficient"
    result["reason"] = None if complete else "insufficient_or_stale"
    return result
