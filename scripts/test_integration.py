"""ทดสอบเว็บกับโมเดลจริงในฐานข้อมูลชั่วคราว ไม่เพิ่มประวัติให้ผู้ใช้"""
import os
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

def main():
    with tempfile.TemporaryDirectory(prefix="chilli-test-") as directory:
        os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(directory) / "test.db")
        os.environ["USE_MOCK_MODEL"] = "0"
        os.environ["ENABLE_SIMULATOR"] = "0"
        from app import config
        config.UPLOAD_DIR = Path(directory) / "uploads"
        from app.main import app
        from app.database import SessionLocal, engine
        from app.models.diagnosis import Diagnosis
        from fastapi.testclient import TestClient
        sample = next((ROOT.parent / "test_upload_images").rglob("*.jpg"))
        with TestClient(app) as client:
            for route in ("/", "/diagnose", "/history"):
                assert client.get(route).status_code == 200, route
            raw = sample.read_bytes()
            def send(data):
                return client.post("/diagnose", data=data, files={"image":("leaf.jpg", raw,"image/jpeg")}, follow_redirects=False)
            response = send({"zone":"1", "plant_id":"P001", "leaf_id":"L01", "image_source":"field", "captured_at":"2026-11-18T12:00:00+07:00"})
            assert response.status_code == 303, response.text
            page = client.get(response.headers["location"])
            assert page.status_code == 200 and "MobileNetV2" in page.text
            with SessionLocal() as db:
                row = db.query(Diagnosis).first()
                assert row.captured_at.hour == 5 and row.plant_id == "P001"
                assert row.sensor_json is None
                assert "3130038c44e8bd1f" in row.model_version
            assert send({"zone":"1"}).status_code == 303
            with SessionLocal() as db:
                assert db.query(Diagnosis).order_by(Diagnosis.id.desc()).first().captured_at is None
            assert send({"zone":"bad"}).status_code == 400
            assert send({"captured_at":"2099-01-01T00:00:00Z"}).status_code == 400
            assert send({"captured_at":"2026-11-18T12:00:00"}).status_code == 400
            assert client.post("/diagnose", files={"image":("bad.jpg",b"not an image")}).status_code == 400
            assert client.get("/history").status_code == 200
            response = client.post("/api/diagnoses", data={"zone":"1", "image_source":"field", "sensor_mode":"demo", "captured_at":"2026-11-18T12:00:00+07:00"}, files={"image":("leaf.jpg",raw,"image/jpeg")})
            assert response.status_code == 200, response.text
            item=response.json()
            assert item["sensor_context"]["status"]=="insufficient"
            assert not item["sensor_context"]["used_by_model"]
            assert client.get("/api/diagnoses/"+str(item["id"])).json()["sensor_context"]==item["sensor_context"]
            assert client.get("/api/environment?mode=live").json()["latest"] is None
            from app.services import object_storage
            config.STORAGE_BACKEND = "supabase"
            before = set(config.UPLOAD_DIR.glob("*.jpg"))
            with patch.object(object_storage, "upload_image", side_effect=lambda p:"diagnoses/"+p.name) as upload:
                response=client.post("/api/diagnoses", data={"zone":"1"},files={"image":("leaf.jpg",raw,"image/jpeg")})
                assert response.status_code==200,response.text
                cloud=response.json()
                assert cloud["image_url"]==f"/api/diagnoses/{cloud['id']}/image"
                assert set(config.UPLOAD_DIR.glob("*.jpg"))==before, "cloud upload must remove temporary image"
                with SessionLocal() as db:
                    assert db.get(Diagnosis,cloud["id"]).image_url.startswith("supabase://diagnoses/")
                with patch.object(object_storage,"signed_image",return_value="https://example.supabase.co/storage/v1/object/sign/test?token=test"):
                    redirect=client.get(cloud["image_url"],follow_redirects=False)
                    assert redirect.status_code==307 and redirect.headers["cache-control"]=="no-store"
            with patch.object(object_storage,"upload_image",side_effect=RuntimeError("simulated failure")):
                response=client.post("/api/diagnoses",files={"image":("leaf.jpg",raw,"image/jpeg")})
                assert response.status_code==503
                assert set(config.UPLOAD_DIR.glob("*.jpg"))==before
            config.STORAGE_BACKEND = "local"
        engine.dispose()
        print("PASS: real model, pages, saved metadata, UTC, unknown capture time, validation, history")

if __name__ == "__main__":
    main()
