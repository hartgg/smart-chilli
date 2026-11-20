"""ข้อมูลสาธิตเท่านั้น ไม่บันทึกลงตารางเซนเซอร์และไม่ป้อนโมเดลโรค"""
import math
from datetime import datetime, timezone

def snapshot(zone="1", mode="demo", now=None):
    now = now or datetime.now(timezone.utc)
    base = int(now.timestamp()) // 300 * 300
    samples = []
    if mode == "demo":
        for i in range(25):
            timestamp = base - (24-i)*300
            phase = timestamp / 3600
            samples.append({
                "measured_at": datetime.fromtimestamp(timestamp, timezone.utc).isoformat(),
                "temperature": round(29 + 3*math.sin(phase/4), 1),
                "humidity": round(72 - 9*math.sin(phase/4) + math.sin(phase), 1),
                "soil_index": round(58 + 5*math.sin(phase/7), 1),
            })
    return {"zone_id": zone, "mode": mode, "is_simulated": mode == "demo",
            "source": "simulator" if mode == "demo" else "not_connected",
            "server_time": now.isoformat(), "sample_interval_seconds": 300,
            "latest": samples[-1] if samples else None, "history": samples}
