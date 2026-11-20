from fastapi.templating import Jinja2Templates
from datetime import timezone, timedelta

from app import config
from app.services.recommendation import LABELS_TH

templates = Jinja2Templates(directory=str(config.BASE_DIR / "app" / "views" / "templates"))


def _thai_dt(d):
    """แสดงวันที่แบบไทย พ.ศ. เช่น 19/11/2569 14:05"""
    if not d:
        return "ไม่ทราบเวลาถ่าย"
    d = d.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=7)))
    return f"{d.day:02d}/{d.month:02d}/{d.year + 543} {d:%H:%M}"


templates.env.filters["thai_dt"] = _thai_dt
templates.env.globals["label_th"] = lambda k: LABELS_TH.get(k, k)
