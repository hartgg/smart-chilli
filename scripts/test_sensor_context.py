"""ทดสอบข้อมูลจำลอง/หน้าต่างเวลาในฐานข้อมูลชั่วคราว ไม่มีผลกับข้อมูลแปลง"""
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(tmp)/"test.db")
        os.environ["ENABLE_SIMULATOR"] = "0"
        from app.database import Base, engine, SessionLocal
        from app import models
        from app.models.environment_sample import EnvironmentSample
        from app.services.simulator import record_current, stored_snapshot
        from app.services.sensor_context import match_context
        Base.metadata.create_all(engine)
        taken = datetime(2026, 11, 20, 10, 0)
        with SessionLocal() as db:
            for minutes in (26,21,16,11,6,1):
                record_current(db, (taken-timedelta(minutes=minutes)).replace(tzinfo=timezone.utc))
            assert db.query(EnvironmentSample).count()==6
            record_current(db, taken.replace(tzinfo=timezone.utc))
            assert db.query(EnvironmentSample).count()==6, "same cadence must not duplicate"
            c=match_context(db,'1',taken,'field','demo')
            assert c['status']=='ready' and c['is_simulated'] and not c['used_by_model']
            assert all(v['valid_bins']==6 for v in c['features'].values())
            assert match_context(db,'1',taken,'dataset','demo')['reason']=='dataset_image'
            assert match_context(db,'1',None,'field','demo')['reason']=='unknown_capture_time'
            assert match_context(db,'2',taken,'field','demo')['status']=='insufficient'
            assert match_context(db,'1',taken,'field','live')['status']=='insufficient'
            assert match_context(db,'1',taken+timedelta(hours=1),'field','demo')['status']=='insufficient'
            # ค่าผิดปกติในสองช่วงต้องไม่ผ่านเกณฑ์ 5/6
            for row in db.query(EnvironmentSample).order_by(EnvironmentSample.id).limit(2):
                row.humidity=150
            db.commit()
            c=match_context(db,'1',taken,'field','demo')
            assert c['status']=='insufficient' and c['features']['humidity']['valid_bins']==4
            # ค่าหลังเวลาถ่ายและขอบเริ่มต้นต้องถูกตัดทิ้ง
            record_current(db,(taken+timedelta(minutes=5)).replace(tzinfo=timezone.utc))
            assert len(match_context(db,'1',taken,'field','demo')['sample_ids'])==6
            c=match_context(db,'1',taken-timedelta(minutes=1),'field','demo')
            assert all(db.get(EnvironmentSample,i).measured_at<=taken-timedelta(minutes=1) for i in c['sample_ids'])
        engine.dispose()
        print('PASS: persisted simulator, cadence, UTC window, missing/outlier/future/zone/mode/dataset exclusions')

if __name__=='__main__': main()
