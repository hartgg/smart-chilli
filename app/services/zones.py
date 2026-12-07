from app import config
from app.models.zone import Zone
from app.models.diagnosis import Diagnosis

def zone_ids(db):
    saved = {z for (z,) in db.query(Diagnosis.zone).distinct() if z}
    return sorted(set(config.ZONES) | saved | {z for (z,) in db.query(Zone.id)})
