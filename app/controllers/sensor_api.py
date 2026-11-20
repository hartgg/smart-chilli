"""Controller: รับข้อมูลจาก ESP32 (JSON)"""
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import config
from app.database import get_db
from app.models.sensor import SensorReading

router = APIRouter(prefix="/api", tags=["sensors"])


class SensorIn(BaseModel):
    zone: str
    temperature: float = Field(ge=-10, le=60)
    humidity: float = Field(ge=0, le=100)
    soil_moisture: float = Field(ge=0, le=100)
    light: float = Field(ge=0)
    is_raining: int = Field(ge=0, le=1)


@router.post("/sensors")
def receive(data: SensorIn, db: Session = Depends(get_db),
            x_api_key: str | None = Header(default=None)):
    if config.SENSOR_API_KEY and x_api_key != config.SENSOR_API_KEY:
        raise HTTPException(status_code=401, detail="invalid api key")
    db.add(SensorReading(**data.model_dump()))
    db.commit()
    return {"status": "ok"}
